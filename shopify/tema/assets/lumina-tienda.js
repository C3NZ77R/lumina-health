/* Lumina Health — comportamiento de la tienda Shopify.
   Los productos los escribe Liquid; aquí solo queda lo que necesita JS:
   ir al tipo elegido, ordenar, «Ver más», compra directa y el contador del carrito. */
(() => {
  const $ = (s, el = document) => el.querySelector(s);

  // Tipo de producto: cada opción es la dirección de su colección
  const tipo = $('[data-ir]');
  if (tipo) tipo.addEventListener('change', () => { location.href = tipo.value; });

  // Orden: lo resuelve Shopify con ?sort_by=
  const orden = $('[data-orden]');
  if (orden) orden.addEventListener('change', () => {
    const u = new URL(location.href);
    u.searchParams.set('sort_by', orden.value);
    u.searchParams.delete('page');
    location.href = u.toString();
  });

  // «Ver más»: trae la página siguiente y agrega sus tarjetas; sin JS el enlace lleva a esa página
  document.addEventListener('click', async e => {
    const mas = e.target.closest('[data-mas]');
    if (!mas) return;
    const lista = $('[data-catalogo]');
    if (!lista) return;
    e.preventDefault();
    mas.classList.add('espera');
    try {
      const r = await fetch(mas.href);
      if (!r.ok) throw new Error(r.status);
      const doc = new DOMParser().parseFromString(await r.text(), 'text/html');
      lista.append(...doc.querySelectorAll('[data-catalogo] > *'));
      const sig = doc.querySelector('[data-mas]');
      if (sig) { mas.href = sig.href; mas.classList.remove('espera'); } else mas.closest('.mas').remove();
    } catch (err) { location.href = mas.href; }
  });

  // Fotos del producto
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-img]');
    const principal = $('#prod-principal');
    if (b && principal) principal.src = b.dataset.img;
  });

  // Carrito: agregar sin salir de la página y compra directa
  const contador = n => document.querySelectorAll('[data-carro]').forEach(b => { b.textContent = n; b.dataset.n = n; });
  const agregar = async form => {
    const r = await fetch(window.lumina.agregar, { method: 'POST', headers: { Accept: 'application/json' }, body: new FormData(form) });
    if (!r.ok) throw new Error(r.status);
    return r.json();
  };
  const aviso = texto => {
    document.querySelectorAll('.aviso').forEach(a => a.remove());
    const a = document.createElement('div');
    a.className = 'aviso'; a.setAttribute('role', 'status');
    a.innerHTML = `<span></span><a href="${window.lumina.carrito}">Ver pedido</a>`;
    a.firstChild.textContent = texto;
    document.body.append(a);
    setTimeout(() => a.remove(), 6000);
  };
  const compra = $('[data-compra]');
  if (compra && window.lumina) {
    compra.addEventListener('submit', async e => {
      e.preventDefault();
      const btn = e.submitter || $('[name=add]', compra);
      btn.classList.add('espera');
      try {
        await agregar(compra);
        const c = await (await fetch(window.lumina.carrito + '.js')).json();
        contador(c.item_count);
        aviso('Agregado al pedido');
      } catch (err) { compra.submit(); }
      btn.classList.remove('espera');
    });
    const directo = $('[data-comprar]', compra);
    if (directo) directo.addEventListener('click', async () => {
      directo.classList.add('espera');
      try { await agregar(compra); location.href = '/checkout'; }
      catch (err) { directo.classList.remove('espera'); compra.submit(); }
    });
  }

  // Relacionados
  const rel = $('[data-relacionados]');
  if (rel && !rel.children.length) fetch(rel.dataset.url).then(r => r.text()).then(html => {
    const nuevo = new DOMParser().parseFromString(html, 'text/html').querySelector('[data-relacionados]');
    if (nuevo && nuevo.children.length) rel.innerHTML = nuevo.innerHTML;
  }).catch(() => {});
})();
