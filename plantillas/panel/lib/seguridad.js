// Contraseñas (PBKDF2-SHA256), sesiones con cookie HttpOnly y utilidades de respuesta.

const ITERATIONS = 100000; // máximo que permite Cloudflare Workers
const COOKIE = 'panel_sesion'; // ponle el nombre del cliente, ej. prinero_sesion
const SESSION_DAYS = 7;
const enc = new TextEncoder();

export const hex = buf => [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');
export const randomHex = bytes => hex(crypto.getRandomValues(new Uint8Array(bytes)));
const sha256 = async text => hex(await crypto.subtle.digest('SHA-256', enc.encode(text)));

export async function hashPassword(password, salt = randomHex(16)) {
  const key = await crypto.subtle.importKey('raw', enc.encode(password), 'PBKDF2', false, ['deriveBits']);
  const bits = await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: enc.encode(salt), iterations: ITERATIONS }, key, 256);
  return { salt, hash: hex(bits) };
}

export async function verifyPassword(password, salt, expected) {
  const { hash } = await hashPassword(password, salt);
  if (hash.length !== expected.length) return false;
  let diff = 0;
  for (let i = 0; i < hash.length; i++) diff |= hash.charCodeAt(i) ^ expected.charCodeAt(i);
  return diff === 0;
}

export function json(data, status = 200, headers = {}) {
  return new Response(JSON.stringify(data), { status, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...headers } });
}
export const fail = (message, status = 400) => json({ error: message }, status);

export async function createSession(env, username) {
  const token = randomHex(32);
  const expires = Date.now() + SESSION_DAYS * 864e5;
  await env.DB.prepare('INSERT INTO sessions (token_hash, username, expires_at) VALUES (?, ?, ?)').bind(await sha256(token), username, expires).run();
  await env.DB.prepare('DELETE FROM sessions WHERE expires_at < ?').bind(Date.now()).run();
  return `${COOKIE}=${token}; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=${SESSION_DAYS * 86400}`;
}

function readToken(request) {
  const cookie = request.headers.get('Cookie') || '';
  const match = cookie.match(new RegExp(`(?:^|;\\s*)${COOKIE}=([a-f0-9]{64})`));
  return match ? match[1] : null;
}

export async function currentUser(env, request) {
  const token = readToken(request);
  if (!token) return null;
  return env.DB.prepare(
    'SELECT u.username, u.name, u.role, u.must_change FROM sessions s JOIN users u ON u.username = s.username WHERE s.token_hash = ? AND s.expires_at > ?'
  ).bind(await sha256(token), Date.now()).first();
}

export async function destroySession(env, request) {
  const token = readToken(request);
  if (token) await env.DB.prepare('DELETE FROM sessions WHERE token_hash = ?').bind(await sha256(token)).run();
  return `${COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=0`;
}

export const destroyUserSessions = (env, username, exceptRequest) => env.DB.prepare('DELETE FROM sessions WHERE username = ?').bind(username).run();

// Máximo 10 intentos fallidos por IP cada 15 minutos.
const WINDOW = 15 * 60 * 1000, MAX_ATTEMPTS = 10;
export async function loginBlocked(env, ip) {
  const row = await env.DB.prepare('SELECT count, first_at FROM login_attempts WHERE ip = ?').bind(ip).first();
  return row && Date.now() - row.first_at < WINDOW && row.count >= MAX_ATTEMPTS;
}
export async function recordFailure(env, ip) {
  const now = Date.now();
  await env.DB.prepare(
    `INSERT INTO login_attempts (ip, count, first_at) VALUES (?1, 1, ?2)
     ON CONFLICT(ip) DO UPDATE SET count = CASE WHEN ?2 - first_at > ?3 THEN 1 ELSE count + 1 END,
                                   first_at = CASE WHEN ?2 - first_at > ?3 THEN ?2 ELSE first_at END`
  ).bind(ip, now, WINDOW).run();
}
export const clearFailures = (env, ip) => env.DB.prepare('DELETE FROM login_attempts WHERE ip = ?').bind(ip).run();

export function validPassword(p) {
  return typeof p === 'string' && p.length >= 8 && p.length <= 128;
}
