#!/usr/bin/env python3
"""Tabla INVIMA: arma, valida, cruza y exporta catalogo/invima.csv.

  init                 crea el maestro (una fila por código de productos_bodega.csv)
  agregar              añade al maestro los códigos de productos_bodega.csv que faltan
  check                valida el maestro; sale con error si rompe una regla
  descargar            baja de datos.gov.co los registros de los titulares conocidos
  cruzar <archivo>     propone coincidencias en catalogo/propuestas.csv (no toca el maestro)
  aplicar              pasa al maestro las propuestas con aceptar=si
  export               escribe salida/con_invima.csv, sin_invima.csv, pendientes_bodega.csv, invima.html
  test                 autoprueba de las reglas de check
"""
import csv, datetime, difflib, html, json, re, sys, unicodedata, urllib.parse, urllib.request
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BODEGA = RAIZ / "productos_bodega.csv"
MAESTRO = RAIZ / "catalogo" / "invima.csv"
FUENTES = RAIZ / "catalogo" / "fuentes"
PROPUESTAS = RAIZ / "catalogo" / "propuestas.csv"
SALIDA = RAIZ / "salida"

COLS = "codigo;descripcion;laboratorio;tipo;registro;estado;vence;titular;fuente;nivel_prueba;nota".split(";")
TIPOS = {"suplemento", "fitoterapeutico", "alimento", "cosmetico", "medicamento", "no_aplica", "desconocido"}
ESTADOS = {"con", "sin", "sin_verificar"}
NIVELES = {"invima", "marca", "tienda", "etiqueta", "bodega"}
FIJOS = {"NLB040": "alerta INVIMA 4-2026 (Ultrateck)"}  # siempre `sin`

# prefijo -> (laboratorio, trozos del nombre del titular en el INVIMA)
LABS = {
    "HTY": ("Healthy America", ["HEALTHY AMERICA"]),
    "SIS": ("Natural System", ["NATURAL SYSTEMS INTERNATIONAL", "NATURAL SYSTEM INTERNATIONAL"]),
    "JQN": ("Jaquin", ["JAQUIN"]),
    "NMD": ("Natural Medy", ["NATURAL MEDY"]),
    "BOT": ("Botanitas", ["MEDICK", "HIGH NUTRITION"]),  # titulares de la marca Botanitas; exigir la marca al aceptar
    "NLB": ("NT Labs", ["NT LABS"]),
    "FUN": ("Funat", ["LABORATORIOS FUNAT"]),
    "MRL": ("Mineralin", ["MINERALIN"]),
    "BIO": ("Biopronat", ["BIOPRONAT"]),
    "3QS": ("3Q", ["3Q S.A.S", "3Q SAS"]),
    "FRE": ("Natural Freshly", ["FRESHLY"]),
    "FIT": ("Fitocol", ["FITOCOL"]),
    "NTF": ("Naturfar", ["NATURFAR"]),
    "LIS": ("Lissia", ["LISSIA LABORATORIOS"]), "HRB": ("Herbeas", []), "LED": ("Ledmar", []), "EDV": ("Edervit", []), "PRO": ("Proteínas", ["NUTRAMERICAN PHARMA"]),  # trozos: titulares.json (PRO: solo Bi Pro; HRB/LED/EDV sin confirmar en etiqueta)
}

FORMATOS = [re.compile(p) for p in (
    r"SD\d{4}-\d{5,7}(-R\d)?",               # suplemento dietario
    r"(RSA|PSA|NSA)-\d{4,7}-\d{4}",          # alimentos (registro, permiso, notificación)
    r"(RSi?A|PSA|NSA)[A-Z]?\d{2,3}[A-Z]\d+", # alimentos, formato antiguo (RSAD16I43210)
    r"NSO[A-Z]\d{4,6}-\d{2}CO[A-Z]?",        # cosméticos y aseo
    r"NSC\d{4}CO\d{3,6}",                    # cosméticos, serie previa
    r"(PFM|PFTI?|PS|MH|MHS|MFT|MF|N)\d{4}-\d{3,7}(-R\d)?",  # fitoterapéutico y homeopático
    r"INVIMA \d{4}[A-Z]{1,3}-\d{6,7}(-R\d)?",    # medicamentos y dispositivos
)]


def leer(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def escribir(ruta, filas, cols):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", encoding="utf-8-sig", newline="") as f:  # BOM: Excel abre las tildes bien
        w = csv.DictWriter(f, cols, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(filas)


def limpia(registro):
    """Quita los espacios y puntos sueltos con que el INVIMA publica algunos números."""
    r = re.sub(r"\s*-\s*", "-", registro.strip(" ."))
    return re.sub(r"^(?!INVIMA)([A-Z]+)\s+", r"\1", re.sub(r"\s+", " ", r))


def formato_ok(registro):
    return any(p.fullmatch(registro.strip()) for p in FORMATOS)


def errores(filas, codigos_bodega, hoy=None):
    hoy = hoy or datetime.date.today().isoformat()
    e = []
    cuenta = Counter(f["codigo"] for f in filas)
    e += [f"{c}: código repetido" for c, n in cuenta.items() if n > 1]
    e += [f"{c}: falta en el maestro" for c in codigos_bodega if c not in cuenta]
    e += [f"{c}: no está en productos_bodega.csv" for c in cuenta if c not in codigos_bodega]
    for f in filas:
        c = f["codigo"]
        if f["estado"] not in ESTADOS: e.append(f"{c}: estado «{f['estado']}» no válido")
        if f["tipo"] not in TIPOS: e.append(f"{c}: tipo «{f['tipo']}» no válido")
        if f["nivel_prueba"] and f["nivel_prueba"] not in NIVELES: e.append(f"{c}: nivel_prueba «{f['nivel_prueba']}» no válido")
        if f["vence"] and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", f["vence"]): e.append(f"{c}: vence debe ser AAAA-MM-DD")
        if f["registro"] and not formato_ok(f["registro"]) and not (f["estado"] != "con" and "formato_dudoso" in f["nota"]):
            e.append(f"{c}: registro «{f['registro']}» no cumple ningún formato conocido")
        if f["estado"] == "con":
            if not (f["registro"] and f["fuente"] and f["nivel_prueba"]): e.append(f"{c}: «con» sin registro, fuente o nivel_prueba")
            if f["vence"] and f["vence"] < hoy: e.append(f"{c}: «con» pero el registro venció el {f['vence']}")
        if c in FIJOS and f["estado"] != "sin": e.append(f"{c}: debe quedar «sin» ({FIJOS[c]})")
    return e


def resumen(filas):
    n = Counter(f["estado"] for f in filas)
    return f"{len(filas)} filas · {n['con']} con · {n['sin']} sin · {n['sin_verificar']} sin_verificar"


def por_laboratorio(filas):
    for lab in dict.fromkeys(f["laboratorio"] for f in filas):
        n = Counter(f["estado"] for f in filas if f["laboratorio"] == lab)
        print(f"  {lab:<16} {n['con']:>4} con · {n['sin']:>4} sin · {n['sin_verificar']:>4} sin_verificar")


def cmd_init():
    if MAESTRO.exists():
        sys.exit(f"{MAESTRO} ya existe; no lo sobrescribo (bórralo a mano si de verdad quieres empezar de cero)")
    filas = [fila_nueva(p) for p in leer(BODEGA)]
    escribir(MAESTRO, filas, COLS)
    print(resumen(filas))


def fila_nueva(p):
    c = p["codigo"]
    f = dict.fromkeys(COLS, "")
    f.update(codigo=c, descripcion=p["descripcion"], laboratorio=LABS[c[:3]][0], tipo="desconocido", estado="sin_verificar")
    if c in FIJOS:
        f.update(estado="sin", nota=FIJOS[c])
    return f


def cmd_agregar():
    """Añade al maestro los códigos de productos_bodega.csv que le faltan; no toca las filas existentes."""
    filas = leer(MAESTRO)
    hay = {f["codigo"] for f in filas}
    nuevas = [fila_nueva(p) for p in leer(BODEGA) if p["codigo"] not in hay]
    escribir(MAESTRO, filas + nuevas, COLS)
    print(f"{len(nuevas)} códigos agregados · " + resumen(filas + nuevas))


def cmd_check():
    filas = leer(MAESTRO)
    e = errores(filas, {p["codigo"] for p in leer(BODEGA)})
    for x in e: print("ERROR", x)
    print(resumen(filas), "·", "OK" if not e else f"{len(e)} errores")
    por_laboratorio(filas)
    sys.exit(1 if e else 0)


def cmd_test():
    base = dict.fromkeys(COLS, "") | {"tipo": "suplemento", "estado": "sin_verificar"}
    ok = base | {"codigo": "A1", "estado": "con", "registro": "SD2019-0001234", "fuente": "https://x", "nivel_prueba": "invima", "vence": "2030-01-01"}
    assert errores([ok], {"A1"}, "2026-11-26") == []
    malas = {  # una fila mala por regla
        "repetido": [ok, ok],
        "falta": [],
        "sin registro": [ok | {"registro": ""}],
        "sin fuente": [ok | {"fuente": ""}],
        "venció": [ok | {"vence": "2025-01-01"}],
        "formato": [ok | {"registro": "SD2019-123"}],
        "fijo": [base | {"codigo": "NLB040", "estado": "con", "registro": "SD2019-0001234", "fuente": "x", "nivel_prueba": "tienda"}],
    }
    for regla, filas in malas.items():
        cods = {"A1"} if regla != "fijo" else {"NLB040"}
        assert errores(filas, cods, "2026-11-26"), f"la regla «{regla}» no saltó"
    assert formato_ok("RSA-0012345-2020") and formato_ok("NSOC12345-21CO") and formato_ok("INVIMA 2019M-0001234-R1")
    assert norm("BIOTINA 900MCG X120 SOF H.A", "HTY") == {"BIOTINA", "900MCG"}
    print(f"test OK ({len(malas)} reglas)")


# --- Pasada 1: datos abiertos -------------------------------------------------

API = "https://www.datos.gov.co/resource/ui32-p9f2.json"  # INFORMACIÓN SOBRE RS Y NSO VIGENTES Y VENCIDAS


def cmd_descargar():
    """Baja los registros cuyo titular (o fabricante/importador) es uno de los 13 laboratorios."""
    trozos = [t for _, ts in LABS.values() for t in ts]
    cond = " OR ".join(f"upper(titular) like '%{t}%' OR upper(nombrerol) like '%{t}%'" for t in trozos)
    vistos, filas, salto = set(), [], 0
    while True:
        q = urllib.parse.urlencode({"$where": cond, "$limit": 5000, "$offset": salto, "$order": "expediente"})
        with urllib.request.urlopen(f"{API}?{q}", timeout=120) as r:
            lote = json.load(r)
        for x in lote:
            k = (x.get("rsynso"), x.get("producto"), x.get("titular"))
            if k in vistos: continue  # el conjunto trae una fila por rol (fabricante, importador…)
            vistos.add(k)
            filas.append({"registro": limpia(x.get("rsynso", "")), "producto": x.get("producto", ""), "titular": x.get("titular", ""),
                          "estado_invima": x.get("estadoregistro", ""), "vence": x.get("fechavencimiento", "")[:10],
                          "grupo": x.get("grupo", ""), "expediente": x.get("expediente", "")})
        if len(lote) < 5000: break
        salto += 5000
    # Marca, forma y presentación solo vienen en los conjuntos por tipo (corte más viejo): se pegan por expediente.
    extra = {}
    exps = sorted({f["expediente"] for f in filas if f["expediente"]})
    for conjunto in ("uqkt-7tia", "k3he-53cu", "avxp-njm3"):  # suplementos, fitoterapéuticos, homeopáticos
        for i in range(0, len(exps), 150):
            q = urllib.parse.urlencode({"$where": "expediente in (%s)" % ",".join(f"'{e}'" for e in exps[i:i + 150]),
                                        "$select": "expediente,marca,forma_farmaceutica,presentacioncomercial", "$limit": 5000})
            with urllib.request.urlopen(f"https://www.datos.gov.co/resource/{conjunto}.json?{q}", timeout=120) as r:
                for x in json.load(r):
                    extra.setdefault(x["expediente"], x)
    # Medicamentos: la presentación está en el CUM (vigentes y en trámite de renovación).
    for conjunto in ("i7cb-raxc", "vgr4-gemg"):
        meds = sorted({f["expediente"] for f in filas if f["grupo"] == "MEDICAMENTOS"})
        for i in range(0, len(meds), 150):
            q = urllib.parse.urlencode({"$where": "expediente in (%s)" % ",".join(f"'{e}'" for e in meds[i:i + 150]),
                                        "$select": "expediente,formafarmaceutica,descripcioncomercial,estadocum", "$limit": 20000})
            with urllib.request.urlopen(f"https://www.datos.gov.co/resource/{conjunto}.json?{q}", timeout=120) as r:
                for x in json.load(r):
                    if x.get("estadocum") != "Activo": continue
                    d = extra.setdefault(x["expediente"], {"forma_farmaceutica": x.get("formafarmaceutica", ""), "presentacioncomercial": ""})
                    if x.get("descripcioncomercial", "") not in d["presentacioncomercial"]:
                        d["presentacioncomercial"] = (d["presentacioncomercial"] + " / " + x["descripcioncomercial"]).strip(" /")
    for f in filas:
        x = extra.get(f["expediente"], {})
        f.update(marca=x.get("marca", ""), forma=x.get("forma_farmaceutica", ""), presentacion=x.get("presentacioncomercial", ""))
    ruta = FUENTES / f"invima_rs_nso_{datetime.date.today().isoformat()}.csv"
    escribir(ruta, filas, ["registro", "producto", "titular", "estado_invima", "vence", "grupo", "expediente", "marca", "forma", "presentacion"])
    print(f"{len(filas)} registros ({len(extra)} con marca y presentación) -> {ruta}")


# Palabras de la bodega que no distinguen un producto: presentación, envase y sigla del laboratorio.
RUIDO = set("""X DE Y CON EN LA EL SOF SOFT SOFTGEL SOFTGELS CAP CAPS CAPSULAS CAPSULA TAB TABS TABLETAS TABLETA GOTAS GOT JRB JARABE
ML GR MG MCG UI KG G UNI FCO FRASCO SACH SOBRES AMP POLVO SPRAY GEL CREMA BLISTER PROM PROMOCION PLASTICO HOJALATA BLANDAS
HA H A NS N S NF NT LABS MNR 3Q FITOCOL BOTANIT NATURFAR BIOPRONAT MINERALIM MINERALIN MEDY JAQUIN FRESLY FRESHLY FUNAT MARCA
PRODUCTO SUPLEMENTO DIETARIO ALIMENTO BASE A VARIEDADES VARIEDAD SABOR SABORES""".split())


def norm(texto, _prefijo=None):
    t = unicodedata.normalize("NFD", texto.upper())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"[X*]\s*\d+(\s*Y\s*\d+)?\s*(ML|GR|G|KG|SOF|CAP|TAB|AMP|SACH)?\b", " ", t)  # X60, *500ML, X30 Y 30
    t = re.sub(r"\b\d+\s*(ML|GR|KG)\b", " ", t)
    t = re.sub(r"(\d)\s+(MG|MCG|UI)\b", r"\1\2", t)
    return {p for p in re.findall(r"[A-Z0-9]+", t) if p not in RUIDO}


def puntaje(a, b):
    """Parte de las palabras de la bodega que aparecen (o casi) en el nombre del INVIMA."""
    if not a or not b: return 0.0
    ok = sum(1 for p in a if p in b or any(difflib.SequenceMatcher(None, p, q).ratio() >= 0.85 for q in b))
    return round(ok / len(a), 2)


FORMAS = {"SOF": "BLANDA", "CAP": "CAPSULA", "TAB": "TABLETA", "SACH": "POLVO", "GOTAS": "SOLUCION", "GOT": "SOLUCION", "JRB": "JARABE"}


def presentacion_ok(descripcion, r):
    """si / no / sin_dato: ¿el registro cubre la cantidad (X60) y la forma (SOF) de la bodega?"""
    if not r.get("presentacion") and not r.get("forma"): return "sin_dato"
    d = descripcion.upper()
    m = re.search(r"[X*]\s*(\d+)\s*(SOF|CAP|TAB|SACH|ML|GR)", d)
    if m and r.get("presentacion") and not re.search(rf"\b{m.group(1)}\b", r["presentacion"]): return "no"
    for sigla, forma in FORMAS.items():
        if re.search(rf"(\b|\d){sigla}\b", d) and r.get("forma") and forma not in r["forma"].upper(): return "no"
    return "si" if m and r.get("presentacion") else "sin_dato"


def cmd_cruzar(archivo):
    registros = leer(archivo)
    for r in registros: r["_n"] = norm(r["producto"] + " " + r.get("marca", ""))
    props = []
    for f in leer(MAESTRO):
        if f["estado"] != "sin_verificar": continue
        trozos = LABS[f["codigo"][:3]][1]
        a = norm(f["descripcion"])
        cands = [(puntaje(a, r["_n"]), r) for r in registros if any(re.search(r"(^|\W)" + re.escape(t), r["titular"].upper()) for t in trozos)]  # \W: «NT LABS» no es «ESTABLISHMENT LABS»
        cands = sorted((c for c in cands if c[0] >= 0.5), key=lambda c: (c[1]["estado_invima"] != "Vigente", -c[0], len(c[1]["_n"])))[:5]
        for p, r in cands:
            props.append({"codigo": f["codigo"], "descripcion": f["descripcion"], "puntaje": p, "registro": r["registro"],
                          "producto_invima": r["producto"], "titular": r["titular"], "estado_invima": r["estado_invima"],
                          "vence": r["vence"], "grupo": r["grupo"], "marca": r.get("marca", ""), "forma": r.get("forma", ""),
                          "presentacion": r.get("presentacion", ""), "presentacion_ok": presentacion_ok(f["descripcion"], r), "fuente": f"{API}?expediente={r['expediente']}", "aceptar": "", "nota": ""})
    escribir(PROPUESTAS, props, ["codigo", "descripcion", "puntaje", "registro", "producto_invima", "titular", "estado_invima", "vence", "grupo", "marca", "forma", "presentacion", "presentacion_ok", "fuente", "aceptar", "nota"])
    print(f"{len(props)} propuestas para {len({p['codigo'] for p in props})} códigos -> {PROPUESTAS} (revisar y marcar aceptar=si)")


GRUPO_TIPO = {"SUPLEMENTO DIETARIO": "suplemento", "FITOTERAPEUTICO": "fitoterapeutico", "ALIMENTOS": "alimento",
              "COSMETICOS": "cosmetico", "MEDICAMENTOS": "medicamento", "HOMEOPATICOS": "medicamento"}


def cmd_aplicar():
    maestro = leer(MAESTRO)
    idx = {f["codigo"]: f for f in maestro}
    n = 0
    for p in leer(PROPUESTAS):
        acc = p["aceptar"].strip().lower()
        if acc not in ("si", "duda"): continue  # duda: guarda el candidato pero la fila sigue sin_verificar
        f = idx[p["codigo"]]
        if f["codigo"] in FIJOS: continue
        vigente = p["estado_invima"].lower().startswith(("vigente", "en tr"))
        vence = p["vence"] if "1901" < p["vence"] < "2999" else ""  # el INVIMA publica 1900/3000 cuando no hay fecha
        estado = "sin_verificar" if acc == "duda" else "con" if vigente else "sin"
        if acc == "duda" and not vigente:  # un registro vencido no se guarda como candidato: solo la nota
            f.update(tipo=GRUPO_TIPO.get(p["grupo"], "desconocido"), fuente=p["fuente"], nivel_prueba="invima", nota=p["nota"])
            n += 1
            continue
        f.update(tipo=GRUPO_TIPO.get(p["grupo"], "desconocido"), registro=p["registro"], vence=vence, titular=p["titular"],
                 fuente=p["fuente"], nivel_prueba="invima", estado=estado,
                 nota=p.get("nota") or ("" if vigente else f"registro {p['estado_invima'].lower()} en el INVIMA desde {p['vence']}"))
        n += 1
    escribir(MAESTRO, maestro, COLS)
    print(f"{n} propuestas aplicadas ·", resumen(maestro))


# --- Entrega ------------------------------------------------------------------

PAGINA = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tabla INVIMA</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Source+Serif+4:opsz,wght@8..60,600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#10191e);--ink:light-dark(#121212,#eef2f4);--mute:light-dark(#5b6670,#9fb0bb);--red:#e3120b;--slate:light-dark(#2e6f8e,#6fb3d4);--panel:light-dark(#e3ecf0,#18262d);--rule:light-dark(#d5dde2,#2b3b44);--ok:light-dark(#11703c,#5fd39a)}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}
.band{padding:clamp(28px,4vw,56px) max(5vw,16px)}.wrap{max-width:1240px;margin:0 auto}
.tab{display:inline-block;background:var(--red);color:#fff;font-weight:600;font-size:14px;padding:4px 12px;margin-bottom:18px}
h1{font:600 clamp(30px,4.4vw,48px)/1.08 "Source Serif 4",Georgia,serif;margin:0 0 14px;text-wrap:balance;max-width:24ch}
.lede{max-width:68ch;color:var(--mute);margin:0 0 26px}
.figs{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));border-top:2px solid var(--ink);border-bottom:1px solid var(--rule)}
.figs div{padding:14px 16px 14px 0}.figs b{display:block;font:600 clamp(26px,3vw,34px)/1.1 "Source Serif 4",Georgia,serif}.figs span{font-size:14px;color:var(--mute)}
.panel{background:var(--panel)}
label{font-size:14px;color:var(--mute);display:block}
input,select,button{font:16px Inter,sans-serif;color:var(--ink);background:var(--bg);border:1px solid var(--rule);border-radius:4px;padding:9px 10px;min-height:44px;width:100%}
input:focus-visible,button:focus-visible,select:focus-visible{outline:3px solid var(--slate);outline-offset:1px}
.bar{display:flex;flex-wrap:wrap;gap:12px;align-items:end;margin-bottom:12px}.bar>*{flex:1 1 200px}
.bar button{flex:0 0 auto;width:auto;cursor:pointer;background:var(--ink);color:var(--bg);border-color:var(--ink);font-weight:600}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}
th{text-align:left;font-weight:600;border-bottom:2px solid var(--ink);padding:8px;white-space:nowrap}
td{border-bottom:1px solid var(--rule);padding:7px 8px;vertical-align:top}td small{display:block;font-size:12px;color:var(--mute)}
.tag{display:inline-block;padding:1px 8px;border-radius:3px;font-weight:600;font-size:13px;white-space:nowrap}
.tag.con{background:light-dark(#dff3e8,#173528);color:var(--ok)}.tag.sin{background:light-dark(#fde2e0,#3a1614);color:var(--red)}.tag.sin_verificar{background:var(--panel);color:var(--mute)}
a{color:var(--slate)}
</style></head><body>
<div class="band"><div class="wrap">
<span class="tab">Registro sanitario</span>
<h1>__CON__ de __TOTAL__ referencias tienen registro INVIMA comprobado</h1>
<p class="lede">Una fila por código de bodega. «Con» exige número de registro vigente y una fuente. «Sin verificar» es lo que falta preguntar a la bodega: no se debe anunciar con INVIMA. Corte: __HOY__.</p>
<div class="figs"><div><b>__CON__</b><span>con INVIMA</span></div><div><b>__SIN__</b><span>sin INVIMA</span></div><div><b>__SV__</b><span>sin verificar</span></div><div><b>__TOTAL__</b><span>referencias</span></div></div>
</div></div>
<div class="band panel"><div class="wrap">
<div class="bar">
<label>Laboratorio<select id="lab"><option value="">Todos</option></select></label>
<label>Estado<select id="est"><option value="">Todos</option><option value="con">Con INVIMA</option><option value="sin">Sin INVIMA</option><option value="sin_verificar">Sin verificar</option></select></label>
<label>Buscar<input id="q" type="search" placeholder="código, producto o registro"></label>
<button id="copiar" type="button">Copiar para Excel</button>
</div>
<p id="cuenta" class="lede" aria-live="polite" style="margin:0 0 10px"></p>
<div class="scroll"><table><thead><tr><th>Código</th><th>Producto</th><th>Laboratorio</th><th>Estado</th><th>Registro</th><th>Vence</th><th>Prueba</th><th>Nota</th></tr></thead><tbody id="tb"></tbody></table></div>
</div></div>
<script>
const D=__DATOS__;
const $=id=>document.getElementById(id),NOMBRE={con:"Con INVIMA",sin:"Sin INVIMA",sin_verificar:"Sin verificar"};
[...new Set(D.map(r=>r.laboratorio))].forEach(l=>$("lab").add(new Option(l,l)));
let vis=D;
function pinta(){
  const l=$("lab").value,e=$("est").value,q=$("q").value.trim().toLowerCase();
  vis=D.filter(r=>(!l||r.laboratorio===l)&&(!e||r.estado===e)&&(!q||(r.codigo+" "+r.descripcion+" "+r.registro).toLowerCase().includes(q)));
  const tb=$("tb");tb.textContent="";
  for(const r of vis){
    const tr=tb.insertRow();
    const c=t=>{const td=tr.insertCell();td.textContent=t;return td};
    c(r.codigo);c(r.descripcion);c(r.laboratorio);
    const s=document.createElement("span");s.className="tag "+r.estado;s.textContent=NOMBRE[r.estado];tr.insertCell().append(s);
    const reg=c("");
    if(r.registro&&/^https?:/.test(r.fuente)){const a=document.createElement("a");a.href=r.fuente;a.textContent=r.registro;a.rel="noopener";a.target="_blank";reg.append(a)}else reg.textContent=r.registro;
    if(r.titular){const sm=document.createElement("small");sm.textContent=r.titular;reg.append(sm)}
    c(r.vence);c(r.nivel_prueba);c(r.nota);
  }
  $("cuenta").textContent=vis.length+" referencias en la vista";
}
["lab","est"].forEach(i=>$(i).onchange=pinta);$("q").oninput=pinta;
$("copiar").onclick=async()=>{
  const cols=["codigo","descripcion","laboratorio","tipo","estado","registro","vence","titular","nivel_prueba","fuente","nota"];
  const t=[cols.join("\\t"),...vis.map(r=>cols.map(k=>String(r[k]).replace(/[\\t\\n]/g," ")).join("\\t"))].join("\\n");
  await navigator.clipboard.writeText(t);$("copiar").textContent="Copiado ("+vis.length+" filas)";setTimeout(()=>$("copiar").textContent="Copiar para Excel",2000);
};
pinta();
</script></body></html>"""


def cmd_export():
    filas = leer(MAESTRO)
    e = errores(filas, {p["codigo"] for p in leer(BODEGA)})
    if e: sys.exit(f"check falla ({len(e)} errores); no exporto")
    con = [f for f in filas if f["estado"] == "con"]
    resto = [f for f in filas if f["estado"] != "con"]  # sin + sin_verificar: nada de esto se anuncia con INVIMA
    pend = [f for f in filas if f["estado"] == "sin_verificar"]
    escribir(SALIDA / "con_invima.csv", con, COLS)
    escribir(SALIDA / "sin_invima.csv", resto, COLS)
    escribir(SALIDA / "pendientes_bodega.csv", pend, ["codigo", "descripcion", "laboratorio", "registro", "nota"])  # registro = candidato por confirmar
    n = Counter(f["estado"] for f in filas)
    pagina = PAGINA
    for k, v in {"__CON__": n["con"], "__SIN__": n["sin"], "__SV__": n["sin_verificar"], "__TOTAL__": len(filas),
                 "__HOY__": datetime.date.today().isoformat()}.items():
        pagina = pagina.replace(k, html.escape(str(v)))
    pagina = pagina.replace("__DATOS__", json.dumps(filas, ensure_ascii=False).replace("</", "<\\/"))
    (SALIDA / "invima.html").write_text(pagina, encoding="utf-8")
    print(f"con_invima.csv {len(con)} · sin_invima.csv {len(resto)} (de ellas {len(pend)} sin verificar -> pendientes_bodega.csv) · invima.html")


if __name__ == "__main__":
    cmds = {"init": cmd_init, "check": cmd_check, "test": cmd_test, "descargar": cmd_descargar,
            "agregar": cmd_agregar, "cruzar": cmd_cruzar, "aplicar": cmd_aplicar, "export": cmd_export}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    cmds[sys.argv[1]](*sys.argv[2:])
