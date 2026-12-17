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
    // Título de cada escena partido en letras, para que entren una por una
    const letras = s => {
      const h = s.querySelector('.esc-tit');
      if (!h || h.dataset.partido) return h ? h.querySelectorAll('.let') : [];
      h.dataset.partido = 1; h.setAttribute('aria-label', h.textContent);
      h.innerHTML = h.textContent.split(' ').map(p => `<span class="pal" aria-hidden="true">${[...p].map(c => `<span class="let">${c}</span>`).join('')}</span>`).join(' ');
      return h.querySelectorAll('.let');
    };
    const caer = { yPercent: 110, rotation: 14, autoAlpha: 0 }, quedar = { yPercent: 0, rotation: 0, autoAlpha: 1, stagger: 0.04, duration: 0.6, ease: 'back.out(1.8)' };
    // Marcador bajo la última palabra de los títulos de sección
    document.querySelectorAll('.sec h2, .galeria h2, .prueba h2').forEach(h => {
      h.innerHTML = h.innerHTML.replace(/(\S+)\s*$/, '<span class="marca">$1</span>');
      ScrollTrigger.create({ trigger: h, start: 'top 85%', once: true, onEnter: () => h.classList.add('visto') });
    });
    if (pin && esc.length) {
      const n = esc.length, H = 0.35;
      const V = window.zendaFrame && esc[0].dataset.frames ? 1.5 : 0;   // tramo de scroll para el video de cada escena
      if (V) window.zendaFrame(esc[0], 0);
      const PER = 1 + H + V, DT = (n - 1) * PER + V;   // cada escena: su video (V), pausa (H) y cambio (1)                       // H = pausa entre cambios
      const centro = ancho ? '75% 50%' : '50% 68%'; // de dónde nace el círculo de color
      const q = (s, sel) => s.querySelector(sel);

      // Entrada de la primera escena al cargar (anima hijos, así no choca con la línea de tiempo)
      gsap.timeline({ defaults: { ease: 'power3.out' } })
        .from(esc[0].querySelectorAll('.esc-txt > *'), { y: 50, autoAlpha: 0, stagger: 0.09, duration: 0.8 }, 0.1)
        .fromTo(letras(esc[0]), caer, quedar, 0.25)
        .from([q(esc[0], '.disco'), q(esc[0], '.esc-prod img')], { scale: 0.92, autoAlpha: 0, duration: 1.1, stagger: 0.08, ease: 'back.out(1.3)' }, 0.15);

      const num = document.querySelector('.hud-num b');
      // Escritorio: el scroll recorre la línea de tiempo. Táctil: cada tramo dispara el cambio completo,
      // para que el banner nunca quede detenido a media transición (sin mover el scroll del usuario).
      const tactil = ScrollTrigger.isTouch === 1;
      let paso, actual = 0;
      const anclaje = {
        trigger: pin, pin: true, start: 'top top', end: () => '+=' + DT / (1 + H) * innerHeight * (V ? 0.6 : 0.75),   // 0,75 pantallas de scroll por escena
        invalidateOnRefresh: true,
        onUpdate: self => {
          const t = self.progress * DT;   // tiempo en la línea de tiempo
          if (V) { const j = Math.min(n - 1, Math.floor(t / PER)); window.zendaFrame(esc[j], Math.min(1, (t - j * PER) / V)); j + 1 < n && t - j * PER > V * 0.4 && window.zendaFrame(esc[j + 1], 0); }   // la escena siguiente se baja a mitad del video, no al cargar
          const i = esc.filter((_, k) => k && t >= (k - 1) * PER + V + H + 0.6).length;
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
        scrollTrigger: tactil ? null : { ...anclaje, scrub: 0.8, snap: { inertia: false, snapTo: esc.flatMap((_, k) => Array.from({ length: V * 40 + 1 }, (_, f) => (k * PER + f / 40) / DT)), duration: { min: 0.2, max: 0.7 }, delay: 0.08, ease: 'power1.inOut' } },
      });
      tl.addLabel('e0', 0);
      esc.forEach((s, i) => {
        if (!i) return;
        const t = (i - 1) * PER + V + H, prev = esc[i - 1];
        tl.fromTo(q(prev, '.esc-prod'), { yPercent: 0, scale: 1, rotation: 0 }, { yPercent: -45, scale: 0.65, rotation: 16, duration: 1, ease: 'power2.in', immediateRender: false }, t)
          .fromTo(q(prev, '.esc-txt'), { y: 0, autoAlpha: 1 }, { y: -70, autoAlpha: 0, duration: 0.5, ease: 'power2.in', immediateRender: false }, t)
          .fromTo(s, { clipPath: `circle(0% at ${centro})` }, { clipPath: `circle(150% at ${centro})`, duration: 1 }, t)
          .fromTo(q(s, '.esc-prod'), { yPercent: 55, scale: 0.45, rotation: -24 }, { yPercent: 0, scale: 1, rotation: 0, duration: 0.9, ease: 'power3.out', immediateRender: true }, t + 0.1)
          .fromTo(s.querySelectorAll('.esc-txt > *'), { y: 70, autoAlpha: 0 }, { y: 0, autoAlpha: 1, stagger: 0.07, duration: 0.55, ease: 'power3.out' }, t + 0.4)
          .fromTo(letras(s), caer, quedar, t + 0.45)
          .addLabel('e' + i, t + 1);
      });
      const D = tl.duration();
      tl.fromTo('.hud-barra i', { scaleX: 1 / n }, { scaleX: 1, ease: 'none', duration: D }, 0)
        .to('.hud-baja', { autoAlpha: 0, duration: 0.2 }, 0.05);

      if (tactil) ScrollTrigger.create(anclaje);   // después de armar la línea de tiempo
    }

    // Toda la página: cada bloque entra con el scroll (sube y aparece) y el scroll lo maneja ida y vuelta
    const bloques = gsap.utils.toArray('main :is(h1,h2,h3,.lede,li,.card,details,article,figure,form,.btn,[data-anim]), .ingr-nube a, .pie-cols > *, .pie-base')
      .filter(e => !e.closest('.hero-pin,.marcas,.cinta,dialog') && !e.matches('.cierre h2'));
    bloques.filter(e => !bloques.some(o => o !== e && o.contains(e))).forEach(e =>
      gsap.from(e, { y: 46, autoAlpha: 0, scale: 0.96, ease: e.closest('.pie') ? 'power3.out' : 'none', scrollTrigger: e.closest('.pie') ? { trigger: e, start: 'top 99%' } : { trigger: e, start: 'top 97%', end: 'top 72%', scrub: 0.5 } }));
    // La cinta de frases se desliza con el scroll, además de su paso automático
    gsap.to('.cinta', { xPercent: -6, ease: 'none', scrollTrigger: { trigger: '.cinta', start: 'top bottom', end: 'bottom top', scrub: 0.5 } });
    // Cierre: el título crece, se enciende y le pasa un brillo mientras se baja
    if (document.querySelector('.cierre h2')) gsap.fromTo('.cierre h2', { scale: 0.5, '--brillo': '120%', '--luz': 0 },
      { scale: 1, '--brillo': '-20%', '--luz': 1, ease: 'none', scrollTrigger: { trigger: '.cierre', start: 'top 85%', end: 'center 55%', scrub: 0.6 } });
    // Botón del cierre: un círculo de color sale del botón y tapa la pantalla antes de ir al catálogo
    const ir = document.querySelector('.cierre .btn');
    ir && ir.addEventListener('click', e => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
      e.preventDefault();
      const r = ir.getBoundingClientRect(), c = `${r.left + r.width / 2}px ${r.top + r.height / 2}px`, v = document.createElement('div');
      v.className = 'yendo'; v.setAttribute('role', 'status'); v.innerHTML = '<b>Yendo al catálogo</b>';
      document.body.append(v);
      setTimeout(() => { location.href = ir.href; }, 1300);   // por si la pestaña frena la animación
      gsap.timeline({ onComplete: () => { location.href = ir.href; } })
        .fromTo(v, { clipPath: `circle(0% at ${c})` }, { clipPath: `circle(150% at ${c})`, duration: 0.6, ease: 'power2.inOut' })
        .from(v.firstChild, { y: 40, autoAlpha: 0, duration: 0.35 }, 0.25).to({}, { duration: 0.2 });
    });
    addEventListener('pageshow', e => e.persisted && document.querySelectorAll('.yendo').forEach(x => x.remove()));   // al volver con «atrás»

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
