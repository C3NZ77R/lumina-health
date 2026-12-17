// Video del hero amarrado al scroll: cuadros webp en assets/hero/<SKU>/NN.webp dibujados en un canvas.
// lumina-motion.js llama zendaFrame(escena, progreso 0..1) mientras la primera escena está anclada.
(() => {
  window.zendaFrame = (esc, p) => {
    const n = +esc.dataset.frames, prod = esc.querySelector('.esc-prod');
    if (!prod) return;
    let { imgs, cv, ctx } = esc._v || {};
    if (!imgs) {
      imgs = Array.from({ length: n }, (_, i) => Object.assign(new Image(), { src: esc.dataset.base ? esc.dataset.base.replace('-01.webp', `-${String(i + 1).padStart(2, '0')}.webp`) : `assets/hero/${esc.dataset.sku}/${String(i + 1).padStart(2, '0')}.webp` }));
      cv = Object.assign(document.createElement('canvas'), { width: 640, height: 640, className: 'esc-video' });
      ctx = cv.getContext('2d');
      prod.append(cv);
      esc._v = { imgs, cv, ctx, ult: -1 };
    }
    const i = Math.round(p * (n - 1)), im = imgs[i];
    if (i === esc._v.ult) return;
    const pinta = () => { ctx.drawImage(im, 0, 0, 640, 640); cv.classList.add('on'); esc._v.ult = i; };
    im.complete && im.naturalWidth ? pinta() : (im.onload = () => i === Math.round(p * (n - 1)) && pinta());
  };
})();
