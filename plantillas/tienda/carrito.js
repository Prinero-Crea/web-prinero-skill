/* Master Web · carrito.js — carrito sin servidor (localStorage) y salida a WhatsApp, link de pago o pasarela.
   Lee window.MW_PRODUCTOS (productos.js) y window.MW_PAGO (pago.js), que genera tienda.py.
   Los precios del navegador son solo para mostrar: la pasarela los recalcula en el servidor (api/checkout.js). */
(function () {
  var CLAVE = 'mw-carrito'
  var P = {}; (window.MW_PRODUCTOS || []).forEach(function (p) { P[p.id] = p })
  var BASE = window.MW_BASE || ''
  var PAGO = window.MW_PAGO || { modo: 'whatsapp', whatsapp: '', moneda: 'COP', negocio: '' }
  var $$ = function (q, r) { return Array.prototype.slice.call((r || document).querySelectorAll(q)) }

  function esc(t) { return String(t == null ? '' : t).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c] }) }
  function leer() { try { return JSON.parse(localStorage.getItem(CLAVE)) || [] } catch (e) { return [] } }
  function guardar(c) { try { localStorage.setItem(CLAVE, JSON.stringify(c)) } catch (e) {} pintarContador(c) }
  function dinero(n) {
    if (typeof n !== 'number') return 'Precio por confirmar'
    try { return new Intl.NumberFormat('es-CO', { style: 'currency', currency: PAGO.moneda || 'COP', maximumFractionDigits: 0 }).format(n) }
    catch (e) { return '$' + Math.round(n).toLocaleString('es-CO') }
  }
  function lineas(c) { return c.filter(function (l) { return P[l.id] }) }
  function total(c) {
    var t = 0, ok = true
    lineas(c).forEach(function (l) { var p = P[l.id]; if (typeof p.precio === 'number') t += p.precio * l.cantidad; else ok = false })
    return { valor: t, completo: ok }
  }
  function pintarContador(c) {
    var n = lineas(c || leer()).reduce(function (a, l) { return a + l.cantidad }, 0)
    $$('[data-carrito-n]').forEach(function (e) { e.textContent = n })
  }
  function avisar(txt) {
    var a = document.querySelector('.mwt-aviso')
    if (!a) { a = document.createElement('p'); a.className = 'mwt-aviso'; a.setAttribute('role', 'status'); a.setAttribute('aria-live', 'polite'); document.body.appendChild(a) }
    a.textContent = txt; a.classList.add('ver')
    clearTimeout(avisar.t); avisar.t = setTimeout(function () { a.classList.remove('ver') }, 2200)
  }

  // Agregar desde la ficha o la grilla
  document.addEventListener('submit', function (ev) {
    var f = ev.target.closest && ev.target.closest('form[data-agregar]')
    if (!f) return
    ev.preventDefault()
    var id = f.getAttribute('data-agregar'), p = P[id]
    if (!p || p.stock === 0) return
    var v = f.querySelector('[name=variante]'), q = f.querySelector('[name=cantidad]')
    var variante = v ? v.value : '', cantidad = Math.max(1, Math.min(99, parseInt(q ? q.value : '1', 10) || 1))
    var c = leer(), l = c.filter(function (x) { return x.id === id && x.variante === variante })[0]
    if (l) l.cantidad += cantidad; else c.push({ id: id, variante: variante, cantidad: cantidad })
    guardar(c); avisar(p.nombre + ' quedó en tu carrito')
  })

  // Página del carrito
  var caja = document.getElementById('mwt-carrito')
  function mensajeWhatsApp(c) {
    var t = total(c), filas = lineas(c).map(function (l) {
      var p = P[l.id]
      return '- ' + l.cantidad + ' × ' + p.nombre + (l.variante ? ' (' + l.variante + ')' : '') + (typeof p.precio === 'number' ? ' · ' + dinero(p.precio * l.cantidad) : '')
    })
    return 'Hola' + (PAGO.negocio ? ' ' + PAGO.negocio : '') + ', quiero hacer este pedido:\n' + filas.join('\n') +
      (t.completo ? '\nTotal: ' + dinero(t.valor) : '\nTotal: por confirmar') + '\n\nMi nombre:\nCiudad y dirección de envío:'
  }
  function pintarCarrito() {
    if (!caja) return
    var c = lineas(leer()), t = total(c)
    var vacio = document.getElementById('mwt-vacio'), lleno = document.getElementById('mwt-lleno')
    vacio.hidden = c.length > 0; lleno.hidden = c.length === 0
    caja.innerHTML = c.map(function (l, i) {
      var p = P[l.id]
      return '<tr><td><img src="' + esc(BASE + p.imagen) + '" alt="' + esc(p.alt) + '" width="64" height="64" loading="lazy"></td>' +
        '<td><a href="' + esc(BASE + p.url) + '">' + esc(p.nombre) + '</a>' + (l.variante ? '<br><small>' + esc(l.variante) + '</small>' : '') + '</td>' +
        '<td><span class="mwt-cant"><button type="button" data-cambia="' + i + '" data-d="-1" aria-label="Quitar uno">−</button><span>' + l.cantidad +
        '</span><button type="button" data-cambia="' + i + '" data-d="1" aria-label="Agregar uno">+</button></span></td>' +
        '<td>' + (typeof p.precio === 'number' ? dinero(p.precio * l.cantidad) : 'Por confirmar') + '</td></tr>'
    }).join('')
    document.getElementById('mwt-total').textContent = t.completo ? dinero(t.valor) : 'Por confirmar'
    var wa = document.getElementById('mwt-wa')
    if (wa && PAGO.whatsapp) wa.href = 'https://wa.me/' + PAGO.whatsapp + '?text=' + encodeURIComponent(mensajeWhatsApp(c))
    var link = document.getElementById('mwt-link'), nota = document.getElementById('mwt-nota-link')
    if (link) {
      var solo = c.length === 1 && P[c[0].id].link_pago
      link.hidden = !solo; if (solo) link.href = P[c[0].id].link_pago
      if (nota) nota.hidden = !(c.length > 1 && PAGO.modo === 'links')
    }
  }
  if (caja) {
    caja.addEventListener('click', function (ev) {
      var b = ev.target.closest('[data-cambia]'); if (!b) return
      var c = lineas(leer()), i = +b.getAttribute('data-cambia')
      c[i].cantidad += +b.getAttribute('data-d'); if (c[i].cantidad < 1) c.splice(i, 1)
      guardar(c); pintarCarrito()
    })
    var pasarela = document.getElementById('mwt-pasarela')
    if (pasarela) pasarela.addEventListener('click', function () {
      pasarela.disabled = true; pasarela.textContent = 'Abriendo el pago…'
      fetch(PAGO.endpoint || '/api/checkout', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ items: lineas(leer()).map(function (l) { return { id: l.id, variante: l.variante, cantidad: l.cantidad } }) }) })
        .then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.url) throw new Error(j.error || 'sin url'); location.href = j.url }) })
        .catch(function () { pasarela.disabled = false; pasarela.textContent = 'Pagar en línea'; avisar('No pudimos abrir el pago. Escríbenos por WhatsApp.') })
    })
    pintarCarrito()
  }

  // Filtros de la grilla
  var filtros = document.querySelector('.mwt-filtros')
  if (filtros) filtros.addEventListener('click', function (ev) {
    var b = ev.target.closest('button'); if (!b) return
    var cat = b.getAttribute('data-cat')
    $$('button', filtros).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)) })
    $$('.mwt-card').forEach(function (c) { c.hidden = cat !== '*' && c.getAttribute('data-cat') !== cat })
  })

  pintarContador()
})()
