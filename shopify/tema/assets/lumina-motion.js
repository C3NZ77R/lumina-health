/* Lumina Health — animación con GSAP + ScrollTrigger.
   El movimiento vive en el hero y en la marquesina de marcas; el resto de la página no se anima.
   Sin movimiento si el usuario pide prefers-reduced-motion. */
const iniciar = () => {
  // La frase y el contador van encima de las escenas: toman el color de texto de la que se ve
  const sobre = document.querySelectorAll('.hud, .lema');
  const tono = e => e && sobre.forEach(x => { x.style.color = getComputedStyle(e).getPropertyValue('--fg'); });
  tono(document.querySelector('.hero-pin .esc'));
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
        .from([q(esc[0], '.disco'), q(esc[0], '.esc-prod img')], { scale: 0.92, autoAlpha: 0, duration: 1.1, stagger: 0.08, ease: 'back.out(1.3)' }, 0.15);

      const num = document.querySelector('.hud-num b');
      // Escritorio: el scroll recorre la línea de tiempo. Táctil: cada tramo dispara el cambio completo,
      // para que el banner nunca quede detenido a media transición (sin mover el scroll del usuario).
      const tactil = ScrollTrigger.isTouch === 1;
      let paso, actual = 0;
      const anclaje = {
        trigger: pin, pin: true, start: 'top top', end: () => '+=' + (n - 1) * innerHeight * 0.75,   // 0,75 pantallas de scroll por escena
        invalidateOnRefresh: true,
        onUpdate: self => {
          const t = self.progress * (n - 1) * (1 + H);   // tiempo en la línea de tiempo
          const i = esc.filter((_, k) => k && t >= (k - 1) * (1 + H) + H + 0.6).length;
          if (num) num.textContent = String(i + 1).padStart(2, '0');
          tono(esc[i]);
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
          .addLabel('e' + i, t + 1);
      });
      const D = tl.duration();
      tl.fromTo('.hud-barra i', { scaleX: 1 / n }, { scaleX: 1, ease: 'none', duration: D }, 0)
        .to('.hud-baja', { autoAlpha: 0, duration: 0.2 }, 0.05);

      if (tactil) ScrollTrigger.create(anclaje);   // después de armar la línea de tiempo
    }

    // Marquesina automática: el contenido va repetido 3 veces, así que mover un tercio hace el bucle sin corte.
    // La fila de arriba va más lenta y la de abajo más rápida, en sentidos opuestos. Se pausa fuera de pantalla.
    const marq = gsap.utils.toArray('.marcas-fila').map((fila, i) =>
      gsap.fromTo(fila, { xPercent: i % 2 ? -100 / 3 : 0 }, { xPercent: i % 2 ? 0 : -100 / 3, duration: (i % 2 ? 3.7 : 6.9) * Math.max(4, fila.children.length / 3), ease: 'none', repeat: -1 }));
    if (marq.length) ScrollTrigger.create({ trigger: '.marcas', start: 'top bottom', end: 'bottom top',
      onToggle: s => marq.forEach(t => (s.isActive ? t.play() : t.pause())) });

  });
};
// Si los datos llegaron antes de que este archivo cargara, arranca de una
window.luminaListo ? iniciar() : document.addEventListener('lumina:listo', iniciar, { once: true });
