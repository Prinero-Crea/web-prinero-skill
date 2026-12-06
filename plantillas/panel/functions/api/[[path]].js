import { GROUPS, FIELDS } from '../../lib/campos.js';
import {
  json, fail, hashPassword, verifyPassword, createSession, currentUser, destroySession,
  destroyUserSessions, loginBlocked, recordFailure, clearFailures, validPassword, randomHex,
} from '../../lib/seguridad.js';

const MAX_UPLOAD = 25 * 1024 * 1024; // límite de un valor en KV
const MEDIA_TYPES = {
  'image/jpeg': 'jpg', 'image/png': 'png', 'image/webp': 'webp', 'image/gif': 'gif', 'image/avif': 'avif',
  'video/mp4': 'mp4', 'video/webm': 'webm',
};
const USERNAME = /^[a-z0-9._-]{3,32}$/;
// Archivo subido desde el panel (/media/…) o archivo propio de la web (img/… o video/…).
const RUTA = /^(\/media\/[a-z0-9]+-[a-f0-9]{12}\.[a-z0-9]{2,5}|(img|video)\/[A-Za-z0-9._\/-]+\.(webp|jpg|jpeg|png|avif|gif|mp4|webm))$/;
const rutaValida = v => typeof v === 'string' && RUTA.test(v) && !v.includes('..');

export async function onRequest(context) {
  const { request, env, params } = context;
  const path = '/' + (params.path || []).join('/');
  const method = request.method;

  // Peticiones que cambian datos solo desde este mismo sitio.
  if (method !== 'GET' && method !== 'HEAD') {
    const origin = request.headers.get('Origin');
    if (!origin || origin !== new URL(request.url).origin) return fail('Origen no permitido', 403);
  }

  try {
    if (path === '/login' && method === 'POST') return await login(request, env);
    if (path === '/logout' && method === 'POST') {
      return json({ ok: true }, 200, { 'Set-Cookie': await destroySession(env, request) });
    }

    const user = await currentUser(env, request);
    if (!user) return fail('Sesión no iniciada', 401);

    if (path === '/me' && method === 'GET') return json(publicUser(user));
    if (path === '/password' && method === 'POST') return await changePassword(request, env, user);
    if (user.must_change) return fail('Debes cambiar tu contraseña antes de continuar', 403);

    if (path === '/schema' && method === 'GET') return json(GROUPS);
    if (path === '/content' && method === 'GET') return await getContent(env);
    if (path === '/content' && method === 'PUT') return await saveContent(request, env, user);
    if (path === '/media' && method === 'POST') return await upload(request, env, user);

    if (path.startsWith('/users')) {
      if (user.role !== 'admin') return fail('Solo el administrador puede gestionar usuarios', 403);
      const target = decodeURIComponent(path.slice('/users/'.length));
      if (path === '/users' && method === 'GET') return await listUsers(env);
      if (path === '/users' && method === 'POST') return await createUser(request, env);
      if (target && method === 'PUT') return await updateUser(request, env, user, target);
      if (target && method === 'DELETE') return await deleteUser(env, user, target);
    }
    return fail('No encontrado', 404);
  } catch (e) {
    console.error(e);
    return fail('Error del servidor. Inténtalo de nuevo.', 500);
  }
}

const publicUser = u => ({ username: u.username, name: u.name, role: u.role, mustChange: !!u.must_change });

async function body(request) {
  try { return await request.json(); } catch { return {}; }
}

async function login(request, env) {
  const ip = request.headers.get('CF-Connecting-IP') || 'local';
  if (await loginBlocked(env, ip)) return fail('Demasiados intentos. Espera 15 minutos.', 429);
  const { username, password } = await body(request);
  const name = String(username || '').trim().toLowerCase();
  const row = name ? await env.DB.prepare('SELECT * FROM users WHERE username = ?').bind(name).first() : null;
  const ok = row && typeof password === 'string' && await verifyPassword(password, row.salt, row.hash);
  if (!ok) {
    await recordFailure(env, ip);
    return fail('Usuario o contraseña incorrectos', 401);
  }
  await clearFailures(env, ip);
  return json(publicUser(row), 200, { 'Set-Cookie': await createSession(env, row.username) });
}

async function changePassword(request, env, user) {
  const { current, password } = await body(request);
  const row = await env.DB.prepare('SELECT salt, hash FROM users WHERE username = ?').bind(user.username).first();
  if (!await verifyPassword(String(current || ''), row.salt, row.hash)) return fail('La contraseña actual no es correcta');
  if (!validPassword(password)) return fail('La nueva contraseña debe tener al menos 8 caracteres');
  if (password === current) return fail('La nueva contraseña debe ser distinta de la actual');
  const { salt, hash } = await hashPassword(password);
  await env.DB.prepare('UPDATE users SET salt = ?, hash = ?, must_change = 0 WHERE username = ?').bind(salt, hash, user.username).run();
  await destroyUserSessions(env, user.username);
  return json({ ok: true }, 200, { 'Set-Cookie': await createSession(env, user.username) });
}

async function getContent(env) {
  const { results } = await env.DB.prepare('SELECT key, value, updated_by, updated_at FROM content').all();
  const values = {};
  for (const r of results) {
    if (!FIELDS[r.key]) continue;
    try { values[r.key] = { value: JSON.parse(r.value), by: r.updated_by, at: r.updated_at }; } catch { /* ignorar */ }
  }
  return json(values);
}

function cleanValue(field, value) {
  const max = field.max || (field.type === 'textarea' ? 1500 : 300);
  const text = (v, label = field.label, lim = max, optional = false) => {
    if (typeof v !== 'string') throw new Error(`"${label}" no es válido`);
    const s = v.replace(/\r\n/g, '\n').trim();
    if (!s && !optional) throw new Error(`"${label}" no puede quedar vacío`);
    if (s.length > lim) throw new Error(`"${label}" supera ${lim} caracteres`);
    return s;
  };
  switch (field.type) {
    case 'image': {
      if (!rutaValida(value)) throw new Error(`"${field.label}": archivo no válido`);
      return value;
    }
    case 'whatsapp': {
      const d = text(value).replace(/\D/g, '');
      if (d.length < 11 || d.length > 15) throw new Error('El WhatsApp debe incluir el indicativo, sin espacios ni símbolos');
      return d;
    }
    case 'instagram': {
      const v = text(value).replace(/^@/, '').replace(/^https?:\/\/(www\.)?instagram\.com\//i, '').replace(/\/.*$/, '');
      if (!/^[A-Za-z0-9._]{1,30}$/.test(v)) throw new Error('El usuario de Instagram solo puede tener letras, números, punto y guion bajo');
      return v;
    }
    case 'items': {
      if (!Array.isArray(value)) throw new Error(`"${field.label}" no es válido`);
      const min = field.min || 1, top = field.maxItems || 20;
      if (value.length < min) throw new Error(`"${field.label}" necesita al menos ${min}`);
      if (value.length > top) throw new Error(`"${field.label}" admite máximo ${top}`);
      return value.map((item, i) => {
        if (!item || typeof item !== 'object') throw new Error(`"${field.label}": la ficha ${i + 1} no es válida`);
        const out = {};
        for (const c of field.cols) {
          const label = `${field.label} · ficha ${i + 1} · ${c.label}`;
          const v = item[c.k];
          if (c.t === 'image' || c.t === 'media') {
            if (!rutaValida(v)) throw new Error(`"${label}": falta el archivo o no es válido`);
            out[c.k] = v;
          } else if (c.t === 'select') {
            if (!c.options.some(([val]) => val === v)) throw new Error(`"${label}" no es válido`);
            out[c.k] = v;
          } else {
            out[c.k] = text(v ?? '', label, c.max || (c.t === 'textarea' ? 1000 : 200), !!c.optional);
          }
        }
        return out;
      });
    }
    default: return text(value);
  }
}

async function saveContent(request, env, user) {
  const { values } = await body(request);
  if (!values || typeof values !== 'object') return fail('Datos no válidos');
  const statements = [];
  try {
    for (const [key, value] of Object.entries(values)) {
      const field = FIELDS[key];
      if (!field) continue;
      if (value === null) {
        statements.push(env.DB.prepare('DELETE FROM content WHERE key = ?').bind(key));
      } else {
        statements.push(env.DB.prepare(
          `INSERT INTO content (key, value, updated_by, updated_at) VALUES (?1, ?2, ?3, datetime('now'))
           ON CONFLICT(key) DO UPDATE SET value = ?2, updated_by = ?3, updated_at = datetime('now')`
        ).bind(key, JSON.stringify(cleanValue(field, value)), user.username));
      }
    }
  } catch (e) {
    return fail(e.message);
  }
  if (statements.length) await env.DB.batch(statements);
  return json({ ok: true, saved: statements.length });
}

async function upload(request, env, user) {
  const size = Number(request.headers.get('Content-Length') || 0);
  if (size > MAX_UPLOAD + 64 * 1024) return fail('El archivo supera 25 MB', 413);
  let form;
  try { form = await request.formData(); } catch { return fail('No se recibió ningún archivo'); }
  const file = form.get('file');
  if (!file || typeof file === 'string') return fail('No se recibió ningún archivo');
  const ext = MEDIA_TYPES[file.type];
  if (!ext) return fail('Formato no permitido. Usa JPG, PNG, WebP, GIF, AVIF, MP4 o WebM.');
  if (file.size > MAX_UPLOAD) return fail('El archivo supera 25 MB', 413);
  const id = `${Date.now().toString(36)}-${randomHex(6)}.${ext}`;
  await env.MEDIA.put(id, await file.arrayBuffer(), { metadata: { type: file.type } });
  await env.DB.prepare('INSERT INTO media (id, name, type, size, uploaded_by) VALUES (?, ?, ?, ?, ?)')
    .bind(id, String(file.name || '').slice(0, 200), file.type, file.size, user.username).run();
  return json({ url: `/media/${id}`, type: file.type });
}

async function listUsers(env) {
  const { results } = await env.DB.prepare('SELECT username, name, role, must_change, created_at FROM users ORDER BY created_at').all();
  return json(results.map(r => ({ ...publicUser(r), createdAt: r.created_at })));
}

async function createUser(request, env) {
  const { username, name, password, role } = await body(request);
  const u = String(username || '').trim().toLowerCase();
  if (!USERNAME.test(u)) return fail('El usuario debe tener de 3 a 32 caracteres: letras minúsculas, números, punto, guion o guion bajo');
  if (!validPassword(password)) return fail('La contraseña debe tener al menos 8 caracteres');
  if (!['admin', 'editor'].includes(role)) return fail('Rol no válido');
  const exists = await env.DB.prepare('SELECT 1 FROM users WHERE username = ?').bind(u).first();
  if (exists) return fail('Ese usuario ya existe');
  const { salt, hash } = await hashPassword(password);
  await env.DB.prepare('INSERT INTO users (username, name, role, salt, hash, must_change) VALUES (?, ?, ?, ?, ?, 0)')
    .bind(u, String(name || '').trim().slice(0, 80), role, salt, hash).run();
  return json({ ok: true }, 201);
}

async function adminCount(env) {
  const r = await env.DB.prepare("SELECT COUNT(*) AS n FROM users WHERE role = 'admin'").first();
  return r.n;
}

async function updateUser(request, env, me, target) {
  const row = await env.DB.prepare('SELECT * FROM users WHERE username = ?').bind(target).first();
  if (!row) return fail('Usuario no encontrado', 404);
  const { name, role, password } = await body(request);
  const statements = [];
  if (typeof name === 'string') statements.push(env.DB.prepare('UPDATE users SET name = ? WHERE username = ?').bind(name.trim().slice(0, 80), target));
  if (role !== undefined) {
    if (!['admin', 'editor'].includes(role)) return fail('Rol no válido');
    if (row.role === 'admin' && role !== 'admin' && await adminCount(env) <= 1) return fail('Debe quedar al menos un administrador');
    statements.push(env.DB.prepare('UPDATE users SET role = ? WHERE username = ?').bind(role, target));
  }
  if (password !== undefined) {
    if (!validPassword(password)) return fail('La contraseña debe tener al menos 8 caracteres');
    const { salt, hash } = await hashPassword(password);
    statements.push(env.DB.prepare('UPDATE users SET salt = ?, hash = ?, must_change = 0 WHERE username = ?').bind(salt, hash, target));
    if (target !== me.username) statements.push(env.DB.prepare('DELETE FROM sessions WHERE username = ?').bind(target));
  }
  if (statements.length) await env.DB.batch(statements);
  return json({ ok: true });
}

async function deleteUser(env, me, target) {
  if (target === me.username) return fail('No puedes eliminar tu propio usuario');
  const row = await env.DB.prepare('SELECT role FROM users WHERE username = ?').bind(target).first();
  if (!row) return fail('Usuario no encontrado', 404);
  if (row.role === 'admin' && await adminCount(env) <= 1) return fail('Debe quedar al menos un administrador');
  await env.DB.batch([
    env.DB.prepare('DELETE FROM sessions WHERE username = ?').bind(target),
    env.DB.prepare('DELETE FROM users WHERE username = ?').bind(target),
  ]);
  return json({ ok: true });
}
