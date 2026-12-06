/* master-web · antes-despues.js — comparador "antes / después" deslizable y accesible. Sin dependencias, ~1 KB.
   <figure class="mw-ad" style="--mw-ad:50%">
     <img class="mw-ad__antes" src="antes.webp" alt="Antes: …" width="1200" height="800">
     <img class="mw-ad__despues" src="despues.webp" alt="Después: …" width="1200" height="800">
     <input class="mw-ad__control" type="range" min="0" max="100" value="50" aria-label="Comparar antes y después">
   </figure>
   Sin JS se ven las dos imágenes una debajo de otra (cada una con su alt). Con teclado: flechas sobre el control. */
(function () {
  document.querySelectorAll('.mw-ad').forEach(function (fig) {
    var ctrl = fig.querySelector('.mw-ad__control');
    if (!ctrl) return;
    fig.classList.add('mw-ad--js');
    function poner(v) { fig.style.setProperty('--mw-ad', v + '%'); }
    ctrl.addEventListener('input', function () { poner(ctrl.value); });
    poner(ctrl.value);
  });
})();
