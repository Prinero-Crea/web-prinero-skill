import { loadContent, renderPage } from '../lib/render.js';

const PRINCIPAL = 'TU-DOMINIO.com'; // cambiar por el dominio del cliente
// Pasar a true SOLO cuando el dominio ya abra con candado: entonces la dirección .pages.dev también lleva al dominio.
const REDIRIGIR_PAGES_DEV = false;

// Cabeceras de seguridad para todo lo que responde el sitio, incluidas la API y las fotos subidas
// (el archivo _headers solo cubre los archivos estáticos).
const SECURITY = {
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
  'X-Frame-Options': 'SAMEORIGIN',
  'Permissions-Policy': 'camera=(), microphone=(), geolocation=(), payment=(), usb=()',
};
function secure(response) {
  const headers = new Headers(response.headers);
  for (const [k, v] of Object.entries(SECURITY)) if (!headers.has(k)) headers.set(k, v);
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}

export async function onRequest(context) {
  const url = new URL(context.request.url);

  // www y (cuando se active) .pages.dev → dominio principal: una sola dirección para Google y los anuncios.
  if (url.hostname === 'www.' + PRINCIPAL || (REDIRIGIR_PAGES_DEV && url.hostname === 'TU-PROYECTO.pages.dev')) {
    url.hostname = PRINCIPAL; url.protocol = 'https:'; url.port = '';
    return Response.redirect(url.toString(), 301);
  }

  const response = await context.next();

  // La página principal se arma con el contenido guardado en el panel.
  const isHome = (url.pathname === '/' || url.pathname === '/index.html') && context.request.method === 'GET';
  // ?original=1 devuelve la página sin cambios (el panel la usa para conocer los textos originales).
  if (!isHome || url.searchParams.has('original') || !response.ok || !(response.headers.get('Content-Type') || '').includes('text/html')) return secure(response);

  let content = {};
  try { content = await loadContent(context.env); } catch (e) { console.error('No se pudo leer el contenido', e); }
  const page = renderPage(response, content);
  const headers = new Headers(page.headers);
  headers.set('Cache-Control', 'no-cache');
  headers.delete('ETag');
  return secure(new Response(page.body, { status: page.status, headers }));
}
