/* master-web · giro360.js — visor "como 3D" a partir de un video de órbita convertido en cuadros.
   Sin dependencias, ~4 KB. Uso:
     <div class="mw-giro" data-cuadros="img/giro/" data-total="72" data-ext="webp" tabindex="0"
          role="img" aria-label="Bicicleta: arrastra o usa las flechas para girarla">
       <img class="mw-giro__poster" src="img/giro/000.webp" alt="" width="1600" height="900">
       <canvas class="mw-giro__lienzo"></canvas>
       <div class="mw-giro__punto" data-en="0-6,66-71" style="--x:62%;--y:58%">…</div>
     </div>
   - Sin JS se ve el póster (cuadro 000). Con JS: arrastre con inercia (mouse y táctil), seguir el puntero
     en escritorio (data-seguir="true"), flechas del teclado, giro lento en reposo hasta la primera interacción.
   - prefers-reduced-motion: sin giro en reposo ni inercia; arrastrar y flechas siguen funcionando.
   - Los puntos [data-en="a-b,c-d"] solo se ven en esos cuadros (vistas donde la pieza está de frente).
   - Puntos con data-ix / data-iy (0-1, posición en el cuadro original) siguen el encuadre; sin ellos, --x/--y en CSS.
   - data-scroll="true": la secuencia avanza con el scroll dentro de un .mw-secuencia alto (300vh por defecto).
   - Encuadre: data-zoom="1.4" agranda el objeto, data-x="0.18" lo corre a la derecha (fracción del ancho),
     data-y="0.05" hacia abajo. El póster sin JS usa object-position con los mismos valores en CSS.
   - Emite el evento "mw-giro" con { cuadro } en el contenedor. */
(function () {
  var reducido = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  function rangos(txt) {
    return (txt || '').split(',').map(function (r) {
      var p = r.split('-').map(Number); return [p[0], isNaN(p[1]) ? p[0] : p[1]];
    });
  }

  function iniciar(caja) {
    var total = parseInt(caja.dataset.total, 10) || 72;
    var base = caja.dataset.cuadros, ext = caja.dataset.ext || 'webp';
    var lienzo = caja.querySelector('.mw-giro__lienzo'), ctx = lienzo.getContext('2d');
    var poster = caja.querySelector('.mw-giro__poster');
    var puntos = [].slice.call(caja.querySelectorAll('[data-en]')).map(function (el) { return { el: el, r: rangos(el.dataset.en) }; });
    var imgs = new Array(total), cargadas = 0, actual = 0, objetivo = 0, vel = 0, tocado = false;
    var arrastre = null, seguir = caja.dataset.seguir === 'true' && matchMedia('(hover: hover) and (pointer: fine)').matches;

    function url(i) { return base + String(i).padStart(3, '0') + '.' + ext; }
    function cargar(i) {
      if (imgs[i]) return;
      var im = new Image(); im.decoding = 'async'; im.src = url(i);
      im.onload = function () { cargadas++; if (cargadas === 1) { caja.classList.add('mw-giro--listo'); dibujar(); } };
      imgs[i] = im;
    }
    // Primero 1 de cada 6 (se puede girar enseguida), luego el resto.
    for (var i = 0; i < total; i += 6) cargar(i);
    setTimeout(function () { for (var j = 0; j < total; j++) cargar(j); }, 400);

    function cercano(i) {
      for (var d = 0; d < total; d++) {
        var a = imgs[(i + d) % total], b = imgs[(i - d + total) % total];
        if (a && a.complete && a.naturalWidth) return a;
        if (b && b.complete && b.naturalWidth) return b;
      }
      return null;
    }

    function ajustar() {
      var r = caja.getBoundingClientRect(), dpr = Math.min(window.devicePixelRatio || 1, 2);
      lienzo.width = Math.round(r.width * dpr); lienzo.height = Math.round(r.height * dpr);
      dibujar();
    }

    function dibujar() {
      var n = ((Math.round(actual) % total) + total) % total, im = cercano(n);
      if (!im) return;
      // data-zoom agranda el objeto; data-x / data-y lo corren (fracción del ancho/alto) para encuadrarlo.
      var zoom = parseFloat(caja.dataset.zoom) || 1, dx = parseFloat(caja.dataset.x) || 0, dy = parseFloat(caja.dataset.y) || 0;
      var W = lienzo.width, H = lienzo.height, k = Math.max(W / im.naturalWidth, H / im.naturalHeight) * zoom;
      var w = im.naturalWidth * k, h = im.naturalHeight * k;
      var ox = (W - w) / 2 + dx * W, oy = (H - h) / 2 + dy * H, dpr = W / (caja.clientWidth || W);
      ctx.clearRect(0, 0, W, H); ctx.drawImage(im, ox, oy, w, h);
      puntos.forEach(function (p) {
        // data-ix / data-iy: posición en la imagen (0-1); se traduce con el mismo zoom y encuadre del dibujo.
        if (p.el.dataset.ix) {
          p.el.style.left = ((ox + parseFloat(p.el.dataset.ix) * w) / dpr) + 'px';
          p.el.style.top = ((oy + parseFloat(p.el.dataset.iy) * h) / dpr) + 'px';
        }
        var ver = p.r.some(function (r) { return n >= r[0] && n <= r[1]; });
        p.el.classList.toggle('mw-giro__punto--visible', ver);
        p.el.toggleAttribute('inert', !ver);
      });
      caja.dispatchEvent(new CustomEvent('mw-giro', { detail: { cuadro: n } }));
    }

    // data-intro: una vuelta completa al cargar que termina de perfil (cuadro 0).
    // data-reposo: tras 2,5 s sin tocarla vuelve sola al perfil, donde se ven los puntos.
    // Sin ninguno de los dos: giro lento continuo hasta la primera interacción.
    var intro = caja.dataset.intro === 'true' && !reducido, reposo = caja.dataset.reposo === 'true';
    var quieto = 0;
    if (intro) { actual = -total; objetivo = 0; tocado = true; }
    function alPerfil() { objetivo = Math.round(objetivo / total) * total; }

    var ultimo = 0;
    function cuadro(t) {
      var dt = Math.min(64, t - (ultimo || t)); ultimo = t;
      if (!arrastre) {
        if (!tocado && !reducido && !reposo) objetivo += dt * 0.006;  // giro lento continuo
        else if (!reducido && Math.abs(vel) > 0.01) { objetivo += vel; vel *= 0.92; }  // inercia
        quieto += dt;
        if (reposo && quieto > 2500 && Math.abs(objetivo - Math.round(objetivo / total) * total) > 0.5) alPerfil();
      } else quieto = 0;
      var antes = Math.round(actual);
      // la intro avanza más suave (≈1,6 s la vuelta); lo demás sigue al dedo con 0.18
      actual += (objetivo - actual) * (reducido ? 1 : (intro && actual < -0.5 ? 0.045 : 0.18));
      if (intro && actual >= -0.5) intro = false;
      if (Math.round(actual) !== antes) dibujar();
      requestAnimationFrame(cuadro);
    }

    var porPx = total / 900;  // 900 px de arrastre = una vuelta
    caja.addEventListener('pointerdown', function (e) {
      // Un toque sobre un punto (botón) es un clic, no un arrastre: no se captura el puntero.
      if (e.target.closest && e.target.closest('[data-en], button, a, input, label')) return;
      tocado = true; arrastre = { x: e.clientX, o: objetivo, t: performance.now() }; vel = 0;
      caja.setPointerCapture(e.pointerId); caja.classList.add('mw-giro--arrastrando');
    });
    caja.addEventListener('pointermove', function (e) {
      if (arrastre) {
        var nuevo = arrastre.o - (e.clientX - arrastre.x) * porPx;
        vel = nuevo - objetivo; objetivo = nuevo;
      } else if (seguir && e.pointerType === 'mouse') {
        var r = caja.getBoundingClientRect(); tocado = true; quieto = 0;
        var meta = ((e.clientX - r.left) / r.width - 0.5) * total * 0.9;
        objetivo = Math.round(objetivo / total) * total + meta;
      }
    });
    function soltar(e) {
      if (!arrastre) return; arrastre = null; caja.classList.remove('mw-giro--arrastrando');
      try { caja.releasePointerCapture(e.pointerId); } catch (_) {}
    }
    caja.addEventListener('pointerup', soltar); caja.addEventListener('pointercancel', soltar);
    caja.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        tocado = true; quieto = 0; objetivo += (e.key === 'ArrowRight' ? 1 : -1) * Math.max(1, Math.round(total / 24));
        e.preventDefault();
      }
    });

    // data-scroll="true": la secuencia avanza con el scroll (estilo página de producto). El contenedor
    // .mw-secuencia (alto, p. ej. 300vh) lleva dentro la caja con position: sticky; top: 0 (ver giro360.css).
    if (caja.dataset.scroll === 'true') {
      intro = false; tocado = true; reposo = false;
      var tramo = caja.closest('.mw-secuencia') || caja.parentElement;
      var alScroll = function () {
        var r = tramo.getBoundingClientRect(), recorrido = Math.max(1, r.height - window.innerHeight);
        var p = Math.min(1, Math.max(0, -r.top / recorrido));
        objetivo = p * (total - 1);
        if (reducido) { actual = objetivo; dibujar(); }
      };
      window.addEventListener('scroll', alScroll, { passive: true });
      alScroll();
    }

    if ('ResizeObserver' in window) new ResizeObserver(ajustar).observe(caja); else window.addEventListener('resize', ajustar);
    ajustar();
    caja.classList.add('mw-giro--js');
    if (poster) poster.setAttribute('aria-hidden', 'true');
    requestAnimationFrame(cuadro);
  }

  document.querySelectorAll('.mw-giro[data-cuadros]').forEach(iniciar);
})();
