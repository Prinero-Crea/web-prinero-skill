// Sirve imágenes y videos subidos desde el panel, con soporte de rangos (necesario para video en iPhone).
export async function onRequestGet({ params, request, env }) {
  const id = String(params.id || '');
  if (!/^[a-z0-9]+-[a-f0-9]{12}\.[a-z0-9]{2,5}$/.test(id)) return new Response('No encontrado', { status: 404 });

  const etag = `"${id}"`;
  if (request.headers.get('If-None-Match') === etag) return new Response(null, { status: 304, headers: { ETag: etag } });

  const { value, metadata } = await env.MEDIA.getWithMetadata(id, { type: 'arrayBuffer', cacheTtl: 86400 });
  if (!value) return new Response('No encontrado', { status: 404 });

  const total = value.byteLength;
  const headers = new Headers({
    'Content-Type': metadata?.type || 'application/octet-stream',
    'Accept-Ranges': 'bytes',
    'Cache-Control': 'public, max-age=31536000, immutable',
    ETag: etag,
    // Un archivo subido nunca se interpreta como página (aunque alguien suba algo disfrazado).
    'X-Content-Type-Options': 'nosniff',
    'Content-Security-Policy': "default-src 'none'; sandbox",
  });

  const range = request.headers.get('Range');
  const match = range && range.match(/^bytes=(\d*)-(\d*)$/);
  if (match && (match[1] || match[2])) {
    let start, end;
    if (match[1]) { start = Number(match[1]); end = match[2] ? Math.min(Number(match[2]), total - 1) : total - 1; }
    else { start = Math.max(0, total - Number(match[2])); end = total - 1; }
    if (start > end || start >= total) {
      headers.set('Content-Range', `bytes */${total}`);
      return new Response(null, { status: 416, headers });
    }
    headers.set('Content-Range', `bytes ${start}-${end}/${total}`);
    headers.set('Content-Length', String(end - start + 1));
    return new Response(value.slice(start, end + 1), { status: 206, headers });
  }
  headers.set('Content-Length', String(total));
  return new Response(value, { headers });
}
export const onRequestHead = onRequestGet;
