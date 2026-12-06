(() => {
'use strict';
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const views = { login: $('#vista-login'), cambio: $('#vista-cambio'), panel: $('#vista-panel') };
let me = null, schema = [], defaults = {}, saved = {}, pending = {};

// ---------- utilidades ----------
class ApiError extends Error { constructor(msg, status) { super(msg); this.status = status; } }
async function api(path, { method = 'GET', data } = {}) {
  const opts = { method, credentials: 'same-origin', headers: {} };
  if (data !== undefined) { opts.headers['Content-Type'] = 'application/json'; opts.body = JSON.stringify(data); }
  let res;
  try { res = await fetch('/api' + path, opts); } catch { throw new ApiError('Sin conexión. Revisa tu internet.', 0); }
  const body = await res.json().catch(() => ({}));
  if (res.status === 401 && path !== '/login' && path !== '/password') { show('login'); throw new ApiError('Tu sesión terminó. Vuelve a entrar.', 401); }
  if (!res.ok) throw new ApiError(body.error || 'Algo salió mal', res.status);
  return body;
}
function show(name) { Object.entries(views).forEach(([k, v]) => { v.hidden = k !== name; }); const f = $('input', views[name]); if (f && name !== 'panel') f.focus(); }
function toast(text, error = false) { const t = $('#toast'); t.textContent = text; t.classList.toggle('err', error); t.classList.add('show'); clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove('show'), 3200); }
function setMsg(form, text, ok = false) { const m = $('.msg', form); m.textContent = text || ''; m.classList.toggle('ok', ok); }
function busy(button, on, label) { if (on) { button.dataset.label = button.textContent; button.textContent = label || 'Un momento…'; } else if (button.dataset.label) button.textContent = button.dataset.label; button.disabled = on; }
function el(tag, props = {}, ...children) { const n = document.createElement(tag); Object.assign(n, props); children.flat().forEach(c => c != null && n.append(c)); return n; }
function generatePassword() { const a = 'abcdefghjkmnpqrstuvwxyzABCDEFGHJKMNPQRSTUVWXYZ23456789'; const r = crypto.getRandomValues(new Uint32Array(14)); return [...r].map(x => a[x % a.length]).join(''); }
// Las rutas propias de la web (img/…) se ven desde /administra con / delante.
const ver = v => (v && !/^(\/|https?:|blob:|data:)/.test(v) ? '/' + v : v);
function eyeButton() { return el('button', { type: 'button', className: 'eye', ariaLabel: 'Mostrar contraseña' }); }

// Ojito: mostrar / ocultar contraseña
document.addEventListener('click', e => {
  const eye = e.target.closest('.eye'); if (!eye) return;
  const input = eye.parentElement.querySelector('input');
  const visible = input.type === 'password';
  input.type = visible ? 'text' : 'password';
  eye.setAttribute('aria-pressed', String(visible));
  eye.setAttribute('aria-label', visible ? 'Ocultar contraseña' : 'Mostrar contraseña');
});
function revealPassword(input) { input.type = 'text'; const eye = input.parentElement.querySelector('.eye'); eye.setAttribute('aria-pressed', 'true'); eye.setAttribute('aria-label', 'Ocultar contraseña'); }

// ---------- inicio ----------
async function start() {
  try { me = await api('/me'); } catch { show('login'); return; }
  if (me.mustChange) { show('cambio'); return; }
  openPanel();
}

$('#form-login').addEventListener('submit', async e => {
  e.preventDefault();
  const f = e.target, button = $('button[type=submit]', f);
  const data = { username: f.username.value.trim(), password: f.password.value };
  if (!data.username || !data.password) return setMsg(f, 'Escribe tu usuario y contraseña');
  busy(button, true, 'Entrando…'); setMsg(f, '');
  try { me = await api('/login', { method: 'POST', data }); f.reset(); me.mustChange ? show('cambio') : openPanel(); }
  catch (err) { setMsg(f, err.message); f.password.select(); }
  finally { busy(button, false); }
});

async function passwordForm(f, after) {
  const button = $('button[type=submit]', f);
  if (f.password.value.length < 8) return setMsg(f, 'La nueva contraseña debe tener al menos 8 caracteres');
  if (f.password.value !== f.confirm.value) return setMsg(f, 'Las contraseñas nuevas no coinciden');
  busy(button, true); setMsg(f, '');
  try { await api('/password', { method: 'POST', data: { current: f.current.value, password: f.password.value } }); f.reset(); $$('.eye', f).forEach(b => b.setAttribute('aria-pressed', 'false')); after(); }
  catch (err) { setMsg(f, err.message); }
  finally { busy(button, false); }
}
$('#form-cambio').addEventListener('submit', e => { e.preventDefault(); passwordForm(e.target, () => { me.mustChange = false; toast('Contraseña guardada'); openPanel(); }); });
$('#form-mi-clave').addEventListener('submit', e => { e.preventDefault(); passwordForm(e.target, () => { setMsg(e.target, 'Contraseña cambiada', true); toast('Contraseña cambiada'); }); });

$('#salir').addEventListener('click', async () => {
  if (Object.keys(pending).length && !confirm('Tienes cambios sin guardar. ¿Salir de todas formas?')) return;
  try { await api('/logout', { method: 'POST' }); } catch { /* da igual */ }
  pending = {}; me = null; show('login');
});

// ---------- pestañas ----------
$$('.tabs [data-tab]').forEach(tab => tab.addEventListener('click', () => {
  $$('.tabs [data-tab]').forEach(t => t.setAttribute('aria-selected', String(t === tab)));
  $$('.tab').forEach(s => { s.hidden = s.id !== 'tab-' + tab.dataset.tab; });
  if (tab.dataset.tab === 'usuarios') loadUsers();
}));

async function openPanel() {
  show('panel');
  $('#quien').textContent = `${me.name || me.username} · ${me.role === 'admin' ? 'Administrador' : 'Editor'}`;
  $$('.solo-admin').forEach(n => { n.hidden = me.role !== 'admin'; });
  $('.tabs [data-tab="contenido"]').click();
  await loadContent();
}

// ---------- contenido ----------
function htmlToText(html) {
  const t = document.createElement('textarea');
  t.innerHTML = html.replace(/<(strong|b|em)\b[^>]*>([\s\S]*?)<\/\1>/gi, '**$2**').replace(/<q>([\s\S]*?)<\/q>/gi, '“$1”').replace(/<br\s*\/?>/gi, '\n').replace(/<[^>]+>/g, '').replace(/[ \t]+/g, ' ');
  return t.value;
}
function readDefault(doc, field) {
  if (field.type === 'whatsapp') return doc.body.dataset.wa || '';
  const node = doc.querySelector(`[data-edit="${field.key}"]`);
  if (!node) return '';
  const attr = node.getAttribute('data-edit-attr');
  if (field.type === 'image' || field.type === 'video') return node.getAttribute(attr || 'src') || '';
  if (field.type === 'items') return [...node.querySelectorAll(field.item)].map(item => {
    const o = {};
    field.cols.forEach(c => {
      const target = c.sel ? item.querySelector(c.sel) : item;
      if (!target) { o[c.k] = ''; return; }
      if (c.attr) { o[c.k] = target.getAttribute(c.attr) || ''; return; }
      const copy = target.cloneNode(true);
      copy.querySelectorAll('[aria-hidden="true"]').forEach(n => { if (n !== copy) n.remove(); });
      o[c.k] = htmlToText(copy.innerHTML).split('\n').map(s => s.trim()).join('\n').trim();
    });
    return o;
  });
  if (field.type === 'gallery') return [...node.children].map(item => {
    const img = item.querySelector('img');
    const cap = item.querySelector('figcaption, span');
    return { src: img ? img.getAttribute('src') : '', caption: cap ? cap.textContent.trim() : '' };
  }).filter(x => x.src);
  if (field.type === 'instagram') { const m = (node.getAttribute('href') || '').match(/instagram\.com\/([^/?#]+)/i); return m ? m[1] : ''; }
  if (field.type === 'email') return (node.getAttribute('href') || '').replace(/^mailto:/i, '');
  if (attr) return node.getAttribute(attr) || '';
  if (node.tagName === 'TITLE') return node.textContent.trim();
  if (field.type === 'list') return [...node.querySelectorAll('span:not([aria-hidden])')].map(c => c.textContent.trim()).filter(Boolean).join('\n');
  if (field.type === 'heading') {
    const copy = node.cloneNode(true);
    const span = [...copy.children].reverse().find(c => c.tagName === 'SPAN');
    const b = span ? htmlToText(span.innerHTML).trim() : '';
    if (span) span.remove();
    return { a: htmlToText(copy.innerHTML).replace(/^\s+/, ''), b };
  }
  return htmlToText(node.innerHTML).split('\n').map(s => s.trim()).join('\n').trim();
}
const current = key => (key in pending ? (pending[key] === null ? defaults[key] : pending[key]) : (saved[key] ? saved[key].value : defaults[key]));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

async function loadContent() {
  const box = $('#grupos');
  box.replaceChildren(el('p', { className: 'loading', textContent: 'Cargando…' }));
  try {
    const [s, c, html] = await Promise.all([
      api('/schema'), api('/content'),
      fetch('/?original=1', { cache: 'no-store' }).then(r => r.text()),
    ]);
    schema = s; saved = c; pending = {};
    const doc = new DOMParser().parseFromString(html, 'text/html');
    defaults = {};
    schema.forEach(g => g.fields.forEach(f => { defaults[f.key] = readDefault(doc, f); }));
    renderGroups();
  } catch (err) {
    box.replaceChildren(el('p', { className: 'msg', textContent: 'No se pudo cargar el contenido: ' + err.message }));
  }
}

function renderGroups() {
  const box = $('#grupos'), open = new Set($$('details.grupo[open]').map(d => d.dataset.id));
  box.replaceChildren(...schema.map((g, i) => {
    const details = el('details', { className: 'grupo', open: open.size ? open.has(g.id) : i === 0 });
    details.dataset.id = g.id;
    details.append(el('summary', {}, el('span', { textContent: g.title }), el('span', { className: 'count', hidden: true })),
      el('div', { className: 'campos' }, g.fields.map(renderField)));
    return details;
  }));
  updateState();
}

function renderField(field) {
  const wrap = el('div', { className: 'campo' });
  wrap.dataset.key = field.key;
  const head = el('div', { className: 'campo-head' }, el('span', { textContent: field.label }));
  if (saved[field.key] && pending[field.key] !== null) {
    head.append(el('span', { className: 'badge saved', textContent: 'Personalizado', title: `Cambiado por ${saved[field.key].by || '—'} el ${saved[field.key].at || ''}` }));
    const restore = el('button', { type: 'button', className: 'link', textContent: 'Volver al original' });
    restore.addEventListener('click', () => { pending[field.key] = null; rerender(field); });
    head.append(restore);
  }
  if (field.key in pending) head.append(el('span', { className: 'badge', textContent: pending[field.key] === null ? 'Se restaurará' : 'Sin guardar' }));
  wrap.append(head);
  const value = current(field.key);
  const set = v => { const base = saved[field.key] ? saved[field.key].value : defaults[field.key]; if (same(v, base)) delete pending[field.key]; else pending[field.key] = v; refreshBadges(wrap, field); updateState(); };

  if (field.type === 'heading') {
    const a = el('textarea', { rows: 2, value: value.a || '' }), b = el('textarea', { rows: 2, value: value.b || '' });
    const both = () => set({ a: a.value, b: b.value });
    a.addEventListener('input', both); b.addEventListener('input', both);
    wrap.append(el('div', { className: 'dos' }, el('label', {}, 'Texto normal', a), el('label', { className: 'destacado' }, 'Texto destacado (en color)', b)));
    wrap.append(el('p', { className: 'help', textContent: 'Pulsa Enter para hacer un salto de línea.' }));
  } else if (field.type === 'image' || field.type === 'video') {
    wrap.append(mediaField(field, value, set));
  } else if (field.type === 'items') {
    wrap.append(itemsField(field, value, set));
  } else {
    const multi = field.type === 'textarea' || field.type === 'list';
    const input = multi ? el('textarea', { rows: 3, value }) : el('input', { value, type: 'text' });
    if (field.type === 'phone' || field.type === 'whatsapp') input.inputMode = 'tel';
    if (field.type === 'email') { input.type = 'email'; input.autocapitalize = 'none'; }
    if (field.type === 'instagram') { input.autocapitalize = 'none'; input.spellcheck = false; }
    input.setAttribute('aria-label', field.label);
    wrap.append(input);
    if (field.max) {
      const counter = el('div', { className: 'counter' });
      const count = () => { counter.textContent = `${input.value.length} / ${field.max - 10}`; counter.classList.toggle('over', input.value.length > field.max - 10); };
      input.addEventListener('input', count); count(); wrap.append(counter);
    }
    input.addEventListener('input', () => set(input.value));
    if (field.type === 'marca') wrap.append(el('p', { className: 'help', textContent: field.help || 'La palabra entre **asteriscos** sale subrayada en dorado.' }));
    else if (multi && field.type === 'textarea') wrap.append(el('p', { className: 'help', textContent: field.help || 'Enter = salto de línea · **texto** = negrita.' }));
    else if (field.help) wrap.append(el('p', { className: 'help', textContent: field.help }));
  }
  return wrap;
}

// Reduce las fotos grandes antes de subirlas (máx. 1600 px, JPEG). Los videos se suben tal cual.
async function shrinkImage(file) {
  if (!/^image\/(jpeg|png|webp)$/.test(file.type) || file.size < 350 * 1024) return file;
  try {
    const bmp = await createImageBitmap(file);
    const scale = Math.min(1, 1600 / Math.max(bmp.width, bmp.height));
    const canvas = document.createElement('canvas');
    canvas.width = Math.round(bmp.width * scale); canvas.height = Math.round(bmp.height * scale);
    canvas.getContext('2d').drawImage(bmp, 0, 0, canvas.width, canvas.height);
    const blob = await new Promise(r => canvas.toBlob(r, 'image/jpeg', 0.82));
    if (!blob || blob.size >= file.size) return file;
    return new File([blob], file.name.replace(/\.\w+$/, '') + '.jpg', { type: 'image/jpeg' });
  } catch { return file; }
}
function uploadFile(file, onProgress) {
  return new Promise((resolve, reject) => {
    const form = new FormData(); form.append('file', file);
    const xhr = new XMLHttpRequest();
    xhr.open('POST', '/api/media');
    xhr.responseType = 'json';
    xhr.upload.onprogress = ev => { if (ev.lengthComputable && onProgress) onProgress(ev.loaded / ev.total); };
    xhr.onload = () => {
      if (xhr.status === 401) { show('login'); return reject(new Error('Tu sesión terminó. Vuelve a entrar.')); }
      if (xhr.status !== 200) return reject(new Error((xhr.response && xhr.response.error) || 'No se pudo subir'));
      resolve(xhr.response.url);
    };
    xhr.onerror = () => reject(new Error('Sin conexión. Inténtalo de nuevo.'));
    xhr.send(form);
  });
}

// Editor de fichas: cada ficha tiene las columnas que define lib/campos.js (texto, foto, video, opción).
function itemsField(field, value, set) {
  let items = (value || []).map(x => ({ ...x }));
  const min = field.min || 1, top = field.maxItems || 20;
  const box = el('div', { className: 'fichas' });
  const list = el('ol', { className: 'fichas-lista' });
  const note = el('p', { className: 'help' });
  const add = el('button', { type: 'button', className: 'btn ghost small agregar', textContent: '+ Agregar' });
  const resumen = () => `${items.length} · mínimo ${min}, máximo ${top}.`;
  const commit = () => { set(items.map(x => ({ ...x }))); note.textContent = resumen() + ' Recuerda guardar los cambios.'; };
  const btn = (label, aria, fn, disabled) => { const b = el('button', { type: 'button', className: 'icon', textContent: label, disabled }); b.setAttribute('aria-label', aria); b.addEventListener('click', fn); return b; };

  function colInput(it, c, i) {
    const v = it[c.k] ?? '';
    if (c.t === 'image' || c.t === 'media') {
      const esVideo = (it.tipo === 'video') || /\.(mp4|webm)$/i.test(v);
      const prev = esVideo ? el('video', { src: ver(v), muted: true, playsInline: true, preload: 'metadata' }) : el('img', { src: ver(v), alt: '' });
      const file = el('input', { type: 'file', hidden: true, accept: c.t === 'media' ? 'image/jpeg,image/png,image/webp,video/mp4,video/webm' : 'image/jpeg,image/png,image/webp' });
      const pick = el('button', { type: 'button', className: 'btn ghost small', textContent: v ? 'Cambiar' : 'Subir archivo' });
      const bar = el('div', { className: 'progress', hidden: true }, el('i'));
      const msg = el('span', { className: 'help', textContent: c.t === 'media' ? 'Foto (JPG, PNG, WebP) o video MP4.' : 'JPG, PNG o WebP.' });
      pick.addEventListener('click', () => file.click());
      file.addEventListener('change', async () => {
        let f = file.files[0]; file.value = '';
        if (!f) return;
        const video = f.type.startsWith('video/');
        if (!video) f = await shrinkImage(f);
        if (f.size > 25 * 1024 * 1024) return toast('El archivo supera 25 MB', true);
        pick.disabled = true; bar.hidden = false; msg.textContent = 'Subiendo…';
        try {
          const url = await uploadFile(f, p => { bar.firstChild.style.width = (p * 100) + '%'; });
          it[c.k] = url;
          if (c.t === 'media' && field.cols.some(x => x.k === 'tipo')) it.tipo = video ? 'video' : 'foto';
          commit(); draw();
        } catch (err) { msg.textContent = err.message; toast(err.message, true); }
        finally { pick.disabled = false; bar.hidden = true; bar.firstChild.style.width = '0'; }
      });
      return el('div', { className: 'ficha-media' }, prev, el('div', { className: 'acciones' }, el('strong', { textContent: c.label }), pick, bar, msg, file));
    }
    let input;
    if (c.t === 'select') {
      input = el('select', {}, c.options.map(([val, txt]) => el('option', { value: val, textContent: txt, selected: val === v })));
      input.addEventListener('change', () => { it[c.k] = input.value; commit(); draw(); });
    } else {
      input = c.t === 'textarea' ? el('textarea', { rows: 3, value: v }) : el('input', { type: 'text', value: v });
      if (c.max) input.maxLength = c.max;
      input.addEventListener('input', () => { it[c.k] = input.value; commit(); });
    }
    input.setAttribute('aria-label', `${c.label} ${i + 1}`);
    return el('label', {}, c.label, input);
  }

  function draw() {
    list.replaceChildren(...items.map((it, i) => el('li', { className: 'ficha' },
      el('div', { className: 'ficha-datos' }, el('span', { className: 'num', textContent: `Ficha ${i + 1}` }), field.cols.map(c => colInput(it, c, i))),
      el('div', { className: 'ficha-botones' },
        btn('↑', 'Subir', () => { [items[i - 1], items[i]] = [items[i], items[i - 1]]; draw(); commit(); }, i === 0),
        btn('↓', 'Bajar', () => { [items[i + 1], items[i]] = [items[i], items[i + 1]]; draw(); commit(); }, i === items.length - 1),
        btn('✕', 'Quitar', () => {
          if (items.length <= min) return toast(`Debe quedar al menos ${min}`, true);
          if (!confirm('¿Quitar esta ficha?')) return;
          items.splice(i, 1); draw(); commit();
        })))));
    add.disabled = items.length >= top;
  }
  add.addEventListener('click', () => {
    if (items.length >= top) return toast(`Máximo ${top}`, true);
    const nuevo = {};
    field.cols.forEach(c => { nuevo[c.k] = c.t === 'select' ? c.options[0][0] : ''; });
    items.push(nuevo); draw(); commit();
    const last = list.lastElementChild; if (last) { last.scrollIntoView({ block: 'nearest' }); const f = last.querySelector('input:not([type=file]),textarea'); if (f) f.focus(); }
  });
  note.textContent = resumen() + (field.help ? ' ' + field.help : '');
  draw();
  box.append(list, add, note);
  return box;
}

function mediaField(field, value, set) {
  const isVideo = field.type === 'video';
  const preview = isVideo ? el('video', { className: 'preview', src: ver(value), muted: true, playsInline: true, preload: 'metadata', controls: true }) : el('img', { className: 'preview', src: ver(value), alt: '' });
  const file = el('input', { type: 'file', accept: isVideo ? 'video/mp4,video/webm' : 'image/jpeg,image/png,image/webp,image/gif,image/avif' });
  const pick = el('button', { type: 'button', className: 'btn ghost small', textContent: isVideo ? 'Cambiar video' : 'Cambiar imagen' });
  const bar = el('div', { className: 'progress', hidden: true }, el('i'));
  const note = el('p', { className: 'help', textContent: isVideo ? 'MP4, máximo 25 MB.' : 'JPG, PNG o WebP, máximo 25 MB. Ideal menos de 500 KB.' });
  pick.addEventListener('click', () => file.click());
  file.addEventListener('change', async () => {
    let f = file.files[0]; file.value = '';
    if (!f) return;
    if (!isVideo) f = await shrinkImage(f);
    if (f.size > 25 * 1024 * 1024) return toast('El archivo supera 25 MB', true);
    const form = new FormData(); form.append('file', f);
    const xhr = new XMLHttpRequest();
    xhr.open('POST', '/api/media');
    xhr.responseType = 'json';
    bar.hidden = false; pick.disabled = true; note.textContent = 'Subiendo…';
    xhr.upload.onprogress = ev => { if (ev.lengthComputable) bar.firstChild.style.width = (ev.loaded / ev.total * 100) + '%'; };
    xhr.onload = () => {
      bar.hidden = true; pick.disabled = false; bar.firstChild.style.width = '0';
      if (xhr.status === 401) { show('login'); return; }
      if (xhr.status !== 200) { note.textContent = (xhr.response && xhr.response.error) || 'No se pudo subir'; toast(note.textContent, true); return; }
      preview.src = xhr.response.url; note.textContent = `Listo: ${f.name}. Recuerda guardar los cambios.`; set(xhr.response.url);
    };
    xhr.onerror = () => { bar.hidden = true; pick.disabled = false; note.textContent = 'Sin conexión. Inténtalo de nuevo.'; };
    xhr.send(form);
  });
  return el('div', { className: 'media' }, preview, el('div', { className: 'acciones' }, pick, bar, note, file));
}

function rerender(field) { const old = $(`.campo[data-key="${field.key}"]`); old.replaceWith(renderField(field)); updateState(); }
function refreshBadges(wrap, field) {
  let badge = $('.badge:not(.saved)', wrap);
  if (field.key in pending) { if (!badge) $('.campo-head', wrap).append(badge = el('span', { className: 'badge' })); badge.textContent = pending[field.key] === null ? 'Se restaurará' : 'Sin guardar'; }
  else if (badge) badge.remove();
}
function updateState() {
  const n = Object.keys(pending).length;
  $('#estado-guardado').textContent = n ? `${n} cambio${n > 1 ? 's' : ''} sin guardar` : 'Sin cambios';
  $('#guardar').disabled = !n; $('#descartar').disabled = !n;
  $$('details.grupo').forEach(d => {
    const g = schema.find(x => x.id === d.dataset.id);
    const k = g.fields.filter(f => f.key in pending).length;
    const c = $('.count', d); c.hidden = !k; c.textContent = k;
  });
}
$('#guardar').addEventListener('click', async e => {
  const button = e.currentTarget;
  busy(button, true, 'Guardando…');
  try {
    await api('/content', { method: 'PUT', data: { values: pending } });
    saved = await api('/content'); pending = {};
    renderGroups();
    toast('Cambios guardados. Ya se ven en la página.');
  } catch (err) { toast(err.message, true); }
  finally { busy(button, false); updateState(); }
});
$('#descartar').addEventListener('click', () => { pending = {}; renderGroups(); });
window.addEventListener('beforeunload', e => { if (Object.keys(pending).length) { e.preventDefault(); e.returnValue = ''; } });

// ---------- usuarios ----------
$('#generar').addEventListener('click', () => { const input = $('#form-usuario').password; input.value = generatePassword(); revealPassword(input); });

$('#form-usuario').addEventListener('submit', async e => {
  e.preventDefault();
  const f = e.target, button = $('button[type=submit]', f);
  const data = { name: f.name.value.trim(), username: f.username.value.trim().toLowerCase(), password: f.password.value, role: f.role.value };
  if (!data.username) return setMsg(f, 'Escribe un nombre de usuario');
  if (data.password.length < 8) return setMsg(f, 'La contraseña debe tener al menos 8 caracteres');
  busy(button, true, 'Agregando…'); setMsg(f, '');
  try {
    await api('/users', { method: 'POST', data });
    setMsg(f, `Usuario "${data.username}" creado. Compártele su usuario y contraseña por un medio privado.`, true);
    f.reset(); $$('.eye', f).forEach(b => b.setAttribute('aria-pressed', 'false')); f.password.type = 'password';
    loadUsers();
  } catch (err) { setMsg(f, err.message); }
  finally { busy(button, false); }
});

async function loadUsers() {
  const box = $('#lista-usuarios');
  box.replaceChildren(el('p', { className: 'loading', textContent: 'Cargando…' }));
  try {
    const users = await api('/users');
    box.replaceChildren(...users.map(u => {
      const isMe = u.username === me.username;
      const row = el('div', { className: 'user-row' },
        el('div', { className: 'info' }, el('strong', { textContent: (u.name || u.username) + (isMe ? ' (tú)' : '') }), el('small', { textContent: '@' + u.username + (u.mustChange ? ' · debe cambiar su contraseña' : '') })),
        el('span', { className: 'role ' + u.role, textContent: u.role === 'admin' ? 'Administrador' : 'Editor' }));
      const pass = el('button', { type: 'button', className: 'btn ghost small', textContent: 'Cambiar contraseña' });
      pass.addEventListener('click', () => resetPassword(u));
      row.append(pass);
      if (!isMe) {
        const role = el('button', { type: 'button', className: 'btn ghost small', textContent: u.role === 'admin' ? 'Hacer editor' : 'Hacer admin' });
        role.addEventListener('click', async () => { try { await api('/users/' + encodeURIComponent(u.username), { method: 'PUT', data: { role: u.role === 'admin' ? 'editor' : 'admin' } }); toast('Rol actualizado'); loadUsers(); } catch (err) { toast(err.message, true); } });
        const del = el('button', { type: 'button', className: 'btn danger small', textContent: 'Eliminar' });
        del.addEventListener('click', () => removeUser(u));
        row.append(role, del);
      }
      return row;
    }));
  } catch (err) { box.replaceChildren(el('p', { className: 'msg', textContent: err.message })); }
}

function dialog(title, body, okLabel, onOk) {
  const d = $('#dialogo'), ok = $('#dlg-ok');
  $('#dlg-titulo').textContent = title; $('#dlg-cuerpo').replaceChildren(body); setMsg($('form', d), '');
  ok.textContent = okLabel;
  ok.onclick = async () => { busy(ok, true); try { await onOk(); d.close(); } catch (err) { setMsg($('form', d), err.message); } finally { busy(ok, false); ok.textContent = okLabel; } };
  d.showModal();
}
function resetPassword(u) {
  const input = el('input', { type: 'password', autocomplete: 'new-password', minLength: 8 });
  const gen = el('button', { type: 'button', className: 'link', textContent: 'Generar una segura' });
  gen.addEventListener('click', () => { input.value = generatePassword(); revealPassword(input); });
  const body = el('label', {}, `Nueva contraseña para @${u.username}`, el('span', { className: 'pass' }, input, eyeButton()), gen);
  dialog('Cambiar contraseña', body, 'Guardar', async () => {
    if (input.value.length < 8) throw new Error('Mínimo 8 caracteres');
    await api('/users/' + encodeURIComponent(u.username), { method: 'PUT', data: { password: input.value } });
    toast('Contraseña actualizada');
  });
  setTimeout(() => input.focus(), 50);
}
function removeUser(u) {
  dialog('Eliminar usuario', el('p', { textContent: `¿Seguro que quieres eliminar a @${u.username}? Ya no podrá entrar al panel.` }), 'Eliminar', async () => {
    await api('/users/' + encodeURIComponent(u.username), { method: 'DELETE' });
    toast('Usuario eliminado'); loadUsers();
  });
}

start();
})();
