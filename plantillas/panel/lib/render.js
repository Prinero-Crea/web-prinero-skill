// Aplica el contenido guardado en el panel sobre public/index.html con HTMLRewriter,
// así la página llega ya actualizada (sin parpadeos y legible por Google).
import { FIELDS } from './campos.js';

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const formatText = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/\r?\n/g, '<br>');
const marca = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<em class="mw-marca">$1</em>');
const digits = s => String(s).replace(/\D/g, '');
const telVisible = wa => { const d = digits(wa); const n = d.startsWith('57') && d.length === 12 ? d.slice(2) : d; return n.length === 10 ? `${n.slice(0, 3)} ${n.slice(3, 6)} ${n.slice(6)}` : '+' + d; };

export async function loadContent(env) {
  const { results } = await env.DB.prepare('SELECT key, value FROM content').all();
  const map = {};
  for (const row of results) {
    if (!FIELDS[row.key]) continue;
    try { map[row.key] = JSON.parse(row.value); } catch { /* valor dañado: se ignora */ }
  }
  return map;
}

// Posiciones del diseño original de la galería (computador). Si la lista cambia, la galería se acomoda sola.
const BENTO = [['v1', 'video'], ['grande', 'foto'], ['a', 'foto'], ['b', 'foto'], ['c', 'foto'], ['v2', 'video'], ['d', 'foto']];
const bentoOriginal = list => list.length === BENTO.length && list.every((o, i) => o.tipo === BENTO[i][1]);

const ITEMS = {
  pares: list => list.map((p, i) =>
    `<button type="button" class="par-btn mw-press" aria-current="${i === 0}" data-src-antes="${esc(p.antes)}" data-src-despues="${esc(p.despues)}" data-titulo="${esc(p.titulo)}" data-antes="Antes: ${esc(p.titulo)}" data-despues="Después: ${esc(p.titulo)}">${esc(p.titulo)}<span class="par-btn__barra" aria-hidden="true"></span></button>`).join(''),

  obras: list => {
    const fijo = bentoOriginal(list);
    let grande = false;
    return list.map((o, i) => {
      const video = o.tipo === 'video';
      const cls = ['obra'];
      if (video) cls.push('obra--video');
      if (fijo) cls.push('obra--' + BENTO[i][0]);
      else if (!video && !grande) { cls.push('obra--grande'); grande = true; }
      const alt = o.alt || o.etiqueta || 'Trabajo de Prinero';
      const media = video
        ? `<video muted playsinline loop preload="metadata" data-src="${esc(o.archivo)}" aria-hidden="true"></video>`
        : `<img src="${esc(o.archivo)}" loading="lazy" alt="${esc(alt)}">`;
      return `<button type="button" class="${cls.join(' ')}" data-tipo="${video ? 'video' : 'foto'}" data-src="${esc(o.archivo)}" data-alt="${esc(alt)}" aria-label="Ver en grande: ${esc(alt)}">${media}`
        + (o.etiqueta ? `<span class="obra__etiqueta">${esc(o.etiqueta)}</span>` : '') + '</button>';
    }).join('');
  },

  servicios: list => list.map(s => `<li><b>${esc(s.nombre)}</b>${s.detalle ? `<span>${esc(s.detalle)}</span>` : ''}</li>`).join(''),

  resenas: list => list.map(r =>
    `<li class="tarjeta-op"><span class="tarjeta-op__estrellas" aria-label="5 de 5 estrellas">★★★★★</span><blockquote><p>${formatText(r.texto)}</p></blockquote><p class="tarjeta-op__autor">${esc(r.autor)}</p></li>`).join(''),

  pasos: list => list.map((p, i) =>
    `<li class="paso" data-revela><span class="paso__num">${i + 1}</span><div><h3>${esc(p.titulo)}</h3><p>${formatText(p.texto)}</p></div></li>`).join(''),

  salon_fotos: list => list.map(f =>
    `<figure class="salon__foto"><img src="${esc(f.foto)}" width="960" height="1200" loading="lazy" alt="${esc(f.alt)}"></figure>`).join(''),

  faq: list => list.map(q =>
    `<details data-revela><summary><h3>${esc(q.pregunta)}</h3></summary><p>${formatText(q.respuesta)}</p></details>`).join(''),

  llegar: list => list.map(l =>
    `<li><span class="llegar__ico" aria-hidden="true">${esc(l.ico)}</span><div><b>${esc(l.titulo)}</b>${l.detalle ? `<span>${esc(l.detalle)}</span>` : ''}</div></li>`).join(''),
};
const itemsHtml = (key, list) => (ITEMS[key] || (/^fam\d_items$/.test(key) ? ITEMS.servicios : null))?.(list);

const faqLd = list => JSON.stringify({
  '@context': 'https://schema.org', '@type': 'FAQPage',
  mainEntity: list.map(q => ({ '@type': 'Question', name: q.pregunta, acceptedAnswer: { '@type': 'Answer', text: q.respuesta.replace(/\*\*/g, '') } })),
}, null, 1).replace(/</g, '\\u003c');

export function renderPage(response, content) {
  const rewriter = new HTMLRewriter();

  rewriter.on('[data-edit]', {
    element(el) {
      const key = el.getAttribute('data-edit');
      const field = FIELDS[key];
      if (!field || !(key in content)) return;
      const value = content[key];
      const attr = el.getAttribute('data-edit-attr');
      if (field.type === 'image') {
        el.setAttribute('src', String(value));
        el.removeAttribute('srcset'); el.removeAttribute('sizes');
      } else if (field.type === 'items') {
        const html = itemsHtml(key, value);
        if (html == null) return;
        el.setInnerContent(html, { html: true });
        if (key === 'obras' && !bentoOriginal(value)) el.setAttribute('class', (el.getAttribute('class') || '') + ' bento--libre');
      } else if (field.type === 'list') {
        const items = String(value).split(/\r?\n/).map(s => s.trim()).filter(Boolean).slice(0, 20);
        const sep = '<i aria-hidden="true">✦</i>';
        // Se repite la lista para que la cinta nunca se vea vacía al deslizarse.
        el.setInnerContent(items.map(s => `<span>${esc(s)}</span>${sep}`).join('') + items.map(s => `<span aria-hidden="true">${esc(s)}</span>${sep}`).join(''), { html: true });
      } else if (field.type === 'marca') {
        el.setInnerContent(marca(value), { html: true });
      } else if (field.type === 'instagram') {
        el.setAttribute('href', `https://www.instagram.com/${encodeURIComponent(value)}/`);
        el.setInnerContent('Instagram @' + esc(value), { html: true });
      } else if (attr) {
        el.setAttribute(attr, String(value));
      } else if (el.tagName === 'title') {
        el.setInnerContent(String(value));
      } else {
        el.setInnerContent(formatText(value), { html: true });
        // La nota de Google se anima contando hasta su valor.
        if (el.getAttribute('data-cuenta') !== null) {
          const n = parseFloat(String(value).replace(',', '.'));
          if (!Number.isNaN(n)) el.setAttribute('data-cuenta', String(n));
        }
      }
    },
  });

  // El espejo de resultados arranca con la primera pareja.
  if (Array.isArray(content.pares) && content.pares.length) {
    const p = content.pares[0];
    rewriter.on('#espejo-firma .mw-ad__antes', { element(el) { el.setAttribute('src', p.antes); el.setAttribute('alt', 'Antes: ' + p.titulo); } });
    rewriter.on('#espejo-firma .mw-ad__despues', { element(el) { el.setAttribute('src', p.despues); el.setAttribute('alt', 'Después: ' + p.titulo); } });
  }

  // Las preguntas frecuentes también se le entregan a Google en formato FAQPage.
  if (Array.isArray(content.faq) && content.faq.length) {
    rewriter.on('#faq-ld', { element(el) { el.setInnerContent(faqLd(content.faq), { html: true }); } });
  }

  if (content.whatsapp && digits(content.whatsapp).length >= 11) {
    const wa = digits(content.whatsapp);
    rewriter.on('a[href^="https://wa.me/"]', {
      element(el) { el.setAttribute('href', el.getAttribute('href').replace(/^https:\/\/wa\.me\/\d+/, 'https://wa.me/' + wa)); },
    });
    rewriter.on('[data-wa-texto]', { element(el) { el.setInnerContent(esc(telVisible(wa)), { html: true }); } });
    rewriter.on('body', { element(el) { el.setAttribute('data-wa', wa); } });
  }

  return rewriter.transform(response);
}
