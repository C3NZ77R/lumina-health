/* Lumina Health — datos y render de productos.
   En Shopify esto lo reemplaza Liquid ({% for product in collection.products %})
   con el mismo HTML de tarjeta; lo único que se conserva es la ficha y los filtros. */
(() => {
  const $ = (s, el = document) => el.querySelector(s);
  const cop = n => '$ ' + n.toLocaleString('es-CO');
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const plano = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

  // Miniatura de 320 px y la de 640 para pantallas densas
  const mini = p => `src="${p.img.replace('.webp', '-320.webp')}" srcset="${p.img.replace('.webp', '-320.webp')} 320w, ${p.img} 640w" sizes="(max-width: 820px) 45vw, 320px"`;

  const tarjeta = (p, base) => `
    <a class="card" href="${base}#${p.sku}" data-sku="${p.sku}">
      <div class="card-img"><img ${mini(p)} alt="${esc(p.nombre)}" loading="lazy" width="320" height="320"></div>
      <div class="card-txt">
        <span class="card-lab">${esc(p.lab)}</span>
        <span class="card-nom">${esc(p.nombre)}</span>
        <span class="card-pre">${esc(p.presentacion)}</span>
        <div class="card-pie"><span class="precio">${cop(p.precio)}</span><span class="card-ver">Ver ficha</span></div>
      </div>
    </a>`;

  const listo = () => { window.luminaListo = true; document.dispatchEvent(new Event('lumina:listo')); };

  fetch('assets/productos.json').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(prods => {
    const porSku = Object.fromEntries(prods.map(p => [p.sku, p]));
    const labs = [...new Set(prods.map(p => p.lab))];

    // Textos con cifras reales
    document.querySelectorAll('[data-dato]').forEach(el => {
      el.textContent = { productos: prods.length, labs: labs.length, registro: prods.filter(p => p.registro).length }[el.dataset.dato];
    });

    // Portada: escenas del hero (en Shopify lo escribe Liquid desde los bloques de la sección)
    document.querySelectorAll('.esc[data-sku]').forEach((s, i) => {
      const p = porSku[s.dataset.sku];
      if (!p) return s.remove();
      const t = esc(s.dataset.titulo || p.nombre), url = 'catalogo.html#' + p.sku;
      s.innerHTML = `
        <div class="esc-palabra" aria-hidden="true">${t} · ${t} · ${t}</div>
        <span class="deco d1"></span><span class="deco d2"></span><span class="deco d3"></span>
        <div class="wrap esc-in">
          <div class="esc-txt">
            <span class="esc-lab">${esc(p.lab)}</span>
            <h2 class="esc-tit">${t}</h2>
            <p class="esc-nom"><b>${esc(p.nombre)}</b><br>${esc(p.presentacion)} · Registro INVIMA ${esc(p.registro)}</p>
            <div class="esc-pie"><span class="esc-precio">${cop(p.precio)}</span>
              <a class="btn" href="${url}">Ver en el catálogo
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a></div>
          </div>
          <a class="esc-prod" href="${url}" tabindex="-1" aria-hidden="true">
            <span class="anillo"></span><span class="disco"></span>
            <img src="${p.img}" alt="" width="640" height="640" fetchpriority="${i ? 'low' : 'high'}">
            <span class="sello"><small>Precio</small>${cop(p.precio)}</span>
          </a>
        </div>`;
    });

    const usados = new Set([...document.querySelectorAll('.esc[data-sku]')].map(a => a.dataset.sku));
    const variados = (n, salto = 0) => {            // uno por laboratorio, en rondas, sin repetir los del hero
      const cola = labs.map(l => prods.filter(p => p.lab === l && !usados.has(p.sku)).slice(salto)), pick = [];
      for (let i = 0; pick.length < n && i < 30; i++) cola.forEach(c => c[i] && pick.length < n && pick.push(c[i]));
      return pick;
    };
    const flecha = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';

    // Portada: categorías por tipo, con conteo real
    const cats = $('[data-categorias]');
    if (cats) {
      const nombres = { 'Suplemento dietario': 'Suplementos', 'Producto fitoterapéutico': 'Fitoterapéuticos', 'Cosmético': 'Cosméticos', 'Alimento': 'Alimentos' };
      const tonos = ['--bg:#0b3d2e;--fg:#fff;--ac:#ffd23f', '--bg:#d9f2a6;--fg:#0b3d2e;--ac:#0b3d2e', '--bg:#ffd23f;--fg:#06140f;--ac:#b01e15', '--bg:#bfebd8;--fg:#0b3d2e;--ac:#14774f'];
      cats.innerHTML = Object.keys(nombres).filter(t => prods.some(p => p.tipo === t)).map((t, i) => {
        const de = prods.filter(p => p.tipo === t), foto = de[Math.floor(de.length / 2)];
        return `<a class="cat" style="${tonos[i % 4]}" href="catalogo.html?tipo=${encodeURIComponent(t)}">
          <span class="cat-n">${de.length} productos</span><h3>${nombres[t]}</h3>
          <span class="cat-ir">${flecha}</span>
          <span class="cat-img"><img ${mini(foto)} alt="" loading="lazy" width="320" height="320"></span></a>`;
      }).join('');
    }

    // Portada: galería horizontal
    const gal = $('[data-galeria]');
    if (gal) gal.insertAdjacentHTML('beforeend', variados(+gal.dataset.galeria).map(p => tarjeta(p, 'catalogo.html')).join('') +
      `<a class="gal-fin" href="catalogo.html"><span>y hay más</span><b>${prods.length}</b>Ver todo el catálogo</a>`);

    // Portada: productos flotando en el cierre
    const flo = $('[data-flotan]');
    if (flo) flo.innerHTML = variados(+flo.dataset.flotan, 2).map((p, i) =>
      `<span class="flo" data-speed="${[0.7, 1.3, 1.6, 0.9, 2, 1.1][i % 6]}"><img ${mini(p)} alt="" loading="lazy" width="320" height="320"></span>`).join('');

    // Marcas
    document.querySelectorAll('.marcas-fila').forEach((fila, i) => {
      const orden = i ? [...labs].reverse() : labs;
      fila.innerHTML = [...orden, ...orden, ...orden].map(l => `<span>${esc(l)}</span>`).join('');
    });

    // Catálogo
    const lista = $('[data-catalogo]');
    if (lista) {
      const TANDA = 24, url = new URLSearchParams(location.search);
      const est = { q: url.get('q') || '', lab: url.get('lab') || '', orden: url.get('orden') || 'lab', tipo: url.get('tipo') || '', n: TANDA };
      if (!labs.includes(est.lab)) est.lab = '';
      const guardar = () => {                       // los filtros quedan en la dirección: se puede compartir y volver atrás
        const u = new URLSearchParams();
        for (const k of ['q', 'lab', 'tipo', 'orden']) if (est[k] && !(k === 'orden' && est[k] === 'lab')) u.set(k, est[k]);
        const s = u.toString();              // u.size no existe en Safari anterior a 17
        history.replaceState(null, '', location.pathname + (s ? '?' + s : '') + location.hash);
      };
      const mas = $('[data-mas]');
      const chips = $('.chips'), cuenta = $('[data-cuenta]');
      chips.innerHTML = ['', ...labs].map(l => `<button class="chip" aria-pressed="${l === est.lab}" data-lab="${esc(l)}">${l ? esc(l) : 'Todos'}</button>`).join('');
      const pintar = () => {
        let v = prods.filter(p => (!est.lab || p.lab === est.lab) && (!est.tipo || p.tipo === est.tipo) && (!est.q || plano(p.nombre + ' ' + p.lab).includes(plano(est.q))));
        if (est.orden === 'menor') v = [...v].sort((a, b) => a.precio - b.precio);
        if (est.orden === 'mayor') v = [...v].sort((a, b) => b.precio - a.precio);
        if (est.orden === 'nombre') v = [...v].sort((a, b) => a.nombre.localeCompare(b.nombre, 'es'));
        lista.innerHTML = v.slice(0, est.n).map(p => tarjeta(p, '')).join('');
        mas.hidden = v.length <= est.n;
        mas.textContent = `Ver ${Math.min(TANDA, v.length - est.n)} más`;
        $('.vacio').hidden = v.length > 0;
        cuenta.textContent = v.length === 1 ? '1 producto' : v.length + ' productos';
      };
      const filtrar = cambio => { Object.assign(est, cambio, { n: TANDA }); guardar(); pintar(); };
      $('#buscar').value = est.q; $('#orden').value = est.orden;
      $('#buscar').addEventListener('input', e => filtrar({ q: e.target.value.trim() }));
      $('#orden').addEventListener('change', e => filtrar({ orden: e.target.value }));
      mas.addEventListener('click', () => { est.n += TANDA; pintar(); });
      const tipo = $('#tipo');
      tipo.insertAdjacentHTML('beforeend', [...new Set(prods.map(p => p.tipo))].map(t => `<option>${esc(t)}</option>`).join(''));
      tipo.value = est.tipo;
      tipo.addEventListener('change', e => filtrar({ tipo: e.target.value }));
      chips.addEventListener('click', e => {
        const b = e.target.closest('.chip'); if (!b) return;
        chips.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', c === b));
        filtrar({ lab: b.dataset.lab });
      });
      pintar();

      // Ficha: se abre con el ancla #SKU (así llegan los enlaces de la portada)
      const dlg = $('dialog.ficha');
      // Shopify: en .ficha-pie va el {% form 'product' %} con el botón de compra
      const abrir = () => {
        const p = porSku[decodeURIComponent(location.hash.slice(1))];
        if (!p) return dlg.open && dlg.close();
        $('.ficha-in', dlg).innerHTML = `
          <div class="ficha-img"><img src="${p.img}" alt="${esc(p.nombre)}" width="640" height="640"></div>
          <div class="ficha-txt">
            <span class="card-lab">${esc(p.lab)}</span>
            <h2 id="ficha-titulo">${esc(p.nombre)}</h2>
            <div class="datos">
              <span><b>Presentación:</b> ${esc(p.presentacion)}</span>
              <span><b>Tipo:</b> ${esc(p.tipo)}</span>
              <span><b>Registro INVIMA:</b> ${esc(p.registro)}</span>
            </div>
            <p class="ficha-desc">${esc(p.descripcion)}</p>
            <div class="ficha-pie">
              <span class="precio">${cop(p.precio)}</span>
            </div>
          </div>`;
        if (!dlg.open) dlg.showModal();
        $('.ficha-txt', dlg).scrollTop = 0;
      };
      const limpiar = () => location.hash && history.replaceState(null, '', location.pathname + location.search);
      dlg.addEventListener('close', limpiar);
      dlg.addEventListener('click', e => { if (e.target === dlg || e.target.closest('.cerrar')) dlg.close(); });
      addEventListener('hashchange', abrir);
      abrir();
    }
    listo();
  }).catch(e => {
    console.error('No se pudo cargar el catálogo', e);
    document.documentElement.classList.remove('anim');
    const v = $('.vacio'); if (v) { v.hidden = false; v.textContent = 'No pudimos cargar el catálogo. Recarga la página.'; }
    listo();
  });
})();
