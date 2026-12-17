/* Zenda — secciones que salen de los datos: nube de ingredientes y ficha de ejemplo del registro.
   En Shopify lo escribe Liquid desde los bloques de cada sección. */
fetch('assets/productos.json').then(r => r.json()).then(prods => {
  const plano = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const nube = document.querySelector('[data-ingredientes]');
  if (nube) nube.innerHTML = nube.dataset.ingredientes.split(',').map(k => {
    const n = prods.filter(p => plano(p.nombre).includes(plano(k))).length;
    return n ? `<a class="ingr" href="catalogo.html?q=${encodeURIComponent(k)}">${k}<sup>${n}</sup></a>` : '';
  }).join('');
  const caja = document.querySelector('[data-ficha]'), p = caja && prods.find(x => x.sku === caja.dataset.ficha);
  if (p) caja.innerHTML = `<a class="ficha-demo" href="catalogo.html#${p.sku}">
      <img src="${p.img}" alt="${p.nombre}" width="640" height="640" loading="lazy">
      <span class="fd-lab">${p.lab}</span><span class="fd-nom">${p.nombre}</span>
      <span class="fd-fila">Presentación<b>${p.presentacion}</b></span>
      <span class="fd-fila">Tipo<b>${p.tipo}</b></span>
      <span class="fd-fila fd-reg">Registro INVIMA<b>${p.registro}</b></span></a>`;
});
