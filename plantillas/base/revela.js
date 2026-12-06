/* master-web · revela.js — activa las entradas de motion.css al hacer scroll. ~1 KB, sin dependencias.
   Sin este archivo la página se ve completa: el estado oculto solo existe con la clase .mw-js.
   El desfase se calcula por lote (lo que entra junto en la pantalla), no por orden de hermano:
   un elemento que entra solo aparece sin esperar. Tope del desfase: 280 ms. */
(function () {
  var raiz = document.documentElement;
  if (!('IntersectionObserver' in window)) return;
  raiz.classList.add('mw-js');
  var io = new IntersectionObserver(function (entradas) {
    var i = 0;
    entradas.forEach(function (e) {
      if (!e.isIntersecting) return;
      if (!e.target.style.getPropertyValue('--mw-i')) e.target.style.setProperty('--mw-i', String(Math.min(i, 4)));
      i += 1;
      e.target.classList.add('mw-visible');
      io.unobserve(e.target);
    });
  }, { rootMargin: '0px 0px -4% 0px', threshold: 0.12 });
  document.querySelectorAll('[data-revela], .mw-mascara').forEach(function (el) { io.observe(el); });
})();
