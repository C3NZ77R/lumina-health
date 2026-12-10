/* Lumina Health — animación con GSAP + ScrollTrigger.
   Contrato con el HTML (se conserva igual en las secciones de Shopify):
     data-anim            entra con fade y 20 px al aparecer en pantalla
     data-batch           sus hijos entran por tandas
     data-speed="0.4"     parallax: se mueve más cuanto mayor el número
     data-cuenta-hasta    cuenta de 0 al número al entrar en pantalla
   Sin movimiento si el usuario pide prefers-reduced-motion. */
const iniciar = () => {
  if (!window.gsap || !window.ScrollTrigger) return document.documentElement.classList.remove('anim');
  gsap.registerPlugin(ScrollTrigger);
  ScrollTrigger.config({ ignoreMobileResize: true });   // iOS: la barra de direcciones cambia el alto y hacía saltar el anclaje
  gsap.defaults({ duration: 0.7, ease: 'power3.out' });

  gsap.matchMedia().add({ mov: '(prefers-reduced-motion: no-preference)', ancho: '(min-width: 821px)' }, ctx => {
    const { mov, ancho } = ctx.conditions;
    if (!mov) return;
    // Hero: una sola línea de tiempo que el scroll recorre (modelo HyperFrames), con el banner anclado
    const pin = document.querySelector('.hero-pin');
    const esc = gsap.utils.toArray('.hero-pin .esc');
    if (pin && esc.length) {
      const n = esc.length, H = 0.35;                       // H = pausa entre cambios
      const centro = ancho ? '75% 50%' : '50% 68%'; // de dónde nace el círculo de color
      const q = (s, sel) => s.querySelector(sel);

      // Entrada de la primera escena al cargar (anima hijos, así no choca con la línea de tiempo)
      gsap.timeline({ defaults: { ease: 'power3.out' } })
        .from(esc[0].querySelectorAll('.esc-txt > *'), { y: 50, autoAlpha: 0, stagger: 0.09, duration: 0.8 }, 0.1)
        .from([q(esc[0], '.disco'), q(esc[0], '.esc-prod img')], { scale: 0.3, rotation: -25, autoAlpha: 0, duration: 1.1, stagger: 0.08, ease: 'back.out(1.3)' }, 0.15)
        .from(q(esc[0], '.anillo'), { scale: 0.6, autoAlpha: 0, duration: 1 }, 0.4)
        .from(q(esc[0], '.sello'), { scale: 0, duration: 0.5, ease: 'back.out(2.5)' }, 0.9)
        .from(esc[0].querySelectorAll('.deco'), { autoAlpha: 0, stagger: 0.1, duration: 0.8 }, 0.5);

      const num = document.querySelector('.hud-num b');
      // Escritorio: el scroll recorre la línea de tiempo. Táctil: cada tramo dispara el cambio completo,
      // para que el banner nunca quede detenido a media transición (sin mover el scroll del usuario).
      const tactil = ScrollTrigger.isTouch === 1;
      let paso, actual = 0;
      const anclaje = {
        trigger: pin, pin: true, start: 'top top', end: () => '+=' + (n - 1) * innerHeight * 0.75,   // 0,75 pantallas de scroll por escena
        invalidateOnRefresh: true,
        onUpdate: self => {
          const i = Math.round(self.progress * (n - 1));
          if (num) num.textContent = String(i + 1).padStart(2, '0');
          if (!tactil || i === actual) return;
          actual = i;
          paso && paso.kill();
          paso = tl.tweenTo('e' + i, { duration: 0.7, ease: 'power2.inOut' });
        },
      };
      const tl = gsap.timeline({
        paused: tactil,
        defaults: { ease: 'power2.inOut' },
        scrollTrigger: tactil ? null : { ...anclaje, scrub: 0.8, snap: { snapTo: 'labels', duration: { min: 0.2, max: 0.7 }, delay: 0.08, ease: 'power1.inOut' } },
      });
      tl.addLabel('e0', 0);
      esc.forEach((s, i) => {
        if (!i) return;
        const t = (i - 1) * (1 + H) + H, prev = esc[i - 1];
        tl.fromTo(q(prev, '.esc-prod'), { yPercent: 0, scale: 1, rotation: 0 }, { yPercent: -45, scale: 0.65, rotation: 16, duration: 1, ease: 'power2.in', immediateRender: false }, t)
          .fromTo(q(prev, '.esc-txt'), { y: 0, autoAlpha: 1 }, { y: -70, autoAlpha: 0, duration: 0.5, ease: 'power2.in', immediateRender: false }, t)
          .fromTo(s, { clipPath: `circle(0% at ${centro})` }, { clipPath: `circle(150% at ${centro})`, duration: 1 }, t)
          .fromTo(q(s, '.esc-prod'), { yPercent: 55, scale: 0.45, rotation: -24 }, { yPercent: 0, scale: 1, rotation: 0, duration: 0.9, ease: 'power3.out', immediateRender: true }, t + 0.1)
          .fromTo(s.querySelectorAll('.esc-txt > *'), { y: 70, autoAlpha: 0 }, { y: 0, autoAlpha: 1, stagger: 0.07, duration: 0.55, ease: 'power3.out' }, t + 0.4)
          .fromTo(q(s, '.sello'), { scale: 0 }, { scale: 1, duration: 0.3, ease: 'back.out(2.5)' }, t + 0.7)
          .addLabel('e' + i, t + 1);
      });
      const D = tl.duration();
      tl.to('.hero-pin .anillo', { rotation: 300, ease: 'none', duration: D }, 0)
        .fromTo('.hero-pin .esc-palabra', { xPercent: 4 }, { xPercent: -34, ease: 'none', duration: D }, 0)
        .to('.hero-pin .deco', { y: i => -(140 + (i % 3) * 110), rotation: i => (i % 2 ? -140 : 160), ease: 'none', duration: D }, 0)
        .fromTo('.hud-barra i', { scaleX: 1 / n }, { scaleX: 1, ease: 'none', duration: D }, 0)
        .to('.hud-baja', { autoAlpha: 0, duration: 0.2 }, 0.05);

      if (tactil) ScrollTrigger.create(anclaje);   // después de armar la línea de tiempo y antes de la galería

      // Flotación suave del producto
      gsap.to('.hero-pin .esc-prod img', { y: -12, duration: 2.6, ease: 'sine.inOut', repeat: -1, yoyo: true });
    }

    // Galería: la sección se ancla y el scroll vertical mueve la pista de lado (solo escritorio)
    const pista = document.querySelector('.gal-pista');
    if (pista && ancho) {
      const largo = () => Math.max(0, pista.scrollWidth - innerWidth);
      const tw = gsap.to(pista, { x: () => -largo(), ease: 'none',
        scrollTrigger: { trigger: '.galeria', pin: true, start: 'top top', end: () => '+=' + largo() * 0.7, scrub: 0.8, invalidateOnRefresh: true } });
      // Teclado: al enfocar una tarjeta, el scroll va a donde esa tarjeta queda a la vista
      pista.addEventListener('focusin', e => {
        const item = e.target.closest('.gal-pista > *'), st = tw.scrollTrigger;
        if (!item || !largo()) return;
        const p = gsap.utils.clamp(0, 1, (item.offsetLeft - innerWidth * 0.2) / largo());
        scrollTo({ top: st.start + (st.end - st.start) * p, behavior: 'instant' });
      });
    }

    // Parallax del resto de secciones
    gsap.utils.toArray('[data-speed]').forEach(el => {
      const d = el.dataset.speed * 120;
      gsap.fromTo(el, { y: d }, { y: -d, ease: 'none',
        scrollTrigger: { trigger: el.closest('section') || el, start: 'top bottom', end: 'bottom top', scrub: 0.6 } });
    });

    // Marquesina automática: el contenido va repetido 3 veces, así que mover un tercio hace el bucle sin corte.
    // La fila de arriba va más lenta y la de abajo más rápida, en sentidos opuestos. Se pausa fuera de pantalla.
    const marq = gsap.utils.toArray('.marcas-fila').map((fila, i) =>
      gsap.fromTo(fila, { xPercent: i % 2 ? -100 / 3 : 0 }, { xPercent: i % 2 ? 0 : -100 / 3, duration: i % 2 ? 26 : 48, ease: 'none', repeat: -1 }));
    if (marq.length) ScrollTrigger.create({ trigger: '.marcas', start: 'top bottom', end: 'bottom top',
      onToggle: s => marq.forEach(t => (s.isActive ? t.play() : t.pause())) });

    // Entradas sueltas
    gsap.utils.toArray('[data-anim]').forEach(el =>
      gsap.from(el, { y: 20, autoAlpha: 0, scrollTrigger: { trigger: el, start: 'top 88%', once: true } }));

    // Entradas por tandas (rejillas de producto)
    gsap.utils.toArray('[data-batch]').forEach(caja => {
      const hijos = [...caja.children];
      if (!hijos.length) return;
      gsap.set(hijos, { autoAlpha: 0, y: 24 });
      ScrollTrigger.batch(hijos, { start: 'top 92%', once: true,
        onEnter: b => gsap.to(b, { autoAlpha: 1, y: 0, stagger: 0.06, duration: 0.6, clearProps: 'transform,opacity,visibility' }) });
      // Si se filtra o reordena, las tarjetas nuevas se ven de una vez
      new MutationObserver(() => ScrollTrigger.refresh()).observe(caja, { childList: true });
    });

    // Cifras
    gsap.utils.toArray('[data-cuenta-hasta]').forEach(el => {
      const fin = +el.textContent || 0, o = { v: 0 };
      gsap.to(o, { v: fin, duration: 1.4, ease: 'power2.out', onUpdate: () => (el.textContent = Math.round(o.v)),
        scrollTrigger: { trigger: el, start: 'top 90%', once: true } });
    });
  });
};
// Si los datos llegaron antes de que este archivo cargara, arranca de una
window.luminaListo ? iniciar() : document.addEventListener('lumina:listo', iniciar, { once: true });
