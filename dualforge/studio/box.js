'use strict';
// What the Studio on the computer and the night work on GitHub share: the lock on everything that is laid down there (the repository
// may be public), and the one-time set-up of GitHub with the sign-in that git already has on this computer.
const crypto = require('crypto');
const zlib = require('zlib');
const { spawn } = require('child_process');

const newKey = () => crypto.randomBytes(32).toString('base64url');
/** iv, what was locked, tag: the same form a browser's own lock uses. The iv comes from the content, so that the same file is not sent twice. */
function lock(key, data) {
  const k = Buffer.from(key, 'base64url'), b = Buffer.isBuffer(data) ? data : zlib.gzipSync(JSON.stringify(data));
  const iv = crypto.createHmac('sha256', k).update('iv').update(b).digest().subarray(0, 12), c = crypto.createCipheriv('aes-256-gcm', k, iv);
  return Buffer.concat([iv, c.update(b), c.final(), c.getAuthTag()]);
}
function open(key, b, raw) {
  const d = crypto.createDecipheriv('aes-256-gcm', Buffer.from(key, 'base64url'), b.subarray(0, 12)); d.setAuthTag(b.subarray(b.length - 16));
  const t = Buffer.concat([d.update(b.subarray(12, b.length - 16)), d.final()]);
  return raw ? t : JSON.parse(zlib.gunzipSync(t));
}

// ---- a sealed box (X25519, XSalsa20, Poly1305): the only form in which GitHub takes a secret
const rot = (x, n) => (x << n) | (x >>> (32 - n)), SIGMA = [0x61707865, 0x3320646e, 0x79622d32, 0x6b206574];
const words = (b) => Array.from({ length: b.length / 4 }, (_, i) => b.readUInt32LE(i * 4)), bytes = (w) => { const b = Buffer.alloc(w.length * 4); w.forEach((x, i) => b.writeUInt32LE(x >>> 0, i * 4)); return b; };
function core(k, n, h) {
  const s = [SIGMA[0], ...k.slice(0, 4), SIGMA[1], ...n, SIGMA[2], ...k.slice(4), SIGMA[3]], x = s.slice();
  const q = (a, b, c, d) => { x[b] ^= rot((x[a] + x[d]) | 0, 7); x[c] ^= rot((x[b] + x[a]) | 0, 9); x[d] ^= rot((x[c] + x[b]) | 0, 13); x[a] ^= rot((x[d] + x[c]) | 0, 18); };
  for (let i = 0; i < 10; i++) { q(0, 4, 8, 12); q(5, 9, 13, 1); q(10, 14, 2, 6); q(15, 3, 7, 11); q(0, 1, 2, 3); q(5, 6, 7, 4); q(10, 11, 8, 9); q(15, 12, 13, 14); }
  return h ? [0, 5, 10, 15, 6, 7, 8, 9].map((i) => x[i]) : x.map((y, i) => (y + s[i]) | 0);
}
function xsalsa(key, nonce, len) {
  const k = core(words(key), words(nonce.subarray(0, 16)), true), n = words(nonce.subarray(16)), out = [];
  for (let i = 0; i * 64 < len; i++) out.push(bytes(core(k, [...n, i, 0], false)));
  return Buffer.concat(out).subarray(0, len);
}
function poly(key, m) {
  const le = (b) => BigInt('0x' + (Buffer.from(b).reverse().toString('hex') || '0')), P = (1n << 130n) - 5n, r = le(key.subarray(0, 16)) & 0x0ffffffc0ffffffc0ffffffc0fffffffn; let a = 0n;
  for (let i = 0; i < m.length; i += 16) { const c = m.subarray(i, i + 16); a = ((a + le(c) + (1n << BigInt(8 * c.length))) * r) % P; }
  return Buffer.from(((a + le(key.subarray(16, 32))) & ((1n << 128n) - 1n)).toString(16).padStart(32, '0'), 'hex').reverse();
}
function blake2b(m, len) {
  const M = (1n << 64n) - 1n, R = (x, n) => ((x >> n) | (x << (64n - n))) & M;
  const IV = [0x6a09e667f3bcc908n, 0xbb67ae8584caa73bn, 0x3c6ef372fe94f82bn, 0xa54ff53a5f1d36f1n, 0x510e527fade682d1n, 0x9b05688c2b3e6c1fn, 0x1f83d9abfb41bd6bn, 0x5be0cd19137e2179n];
  const S = ['0123456789abcdef', 'ea489fd61c02b753', 'b8c052fdae367194', '7931dcbe265a40f8', '905724afe1bc683d', '2c6a0b834d75fe19', 'c51fed4a0763928b', 'db7ec13950f4862a', '6fe9b308c2d714a5', 'a2847615fb9e3cd0'].map((r) => [...r].map((c) => parseInt(c, 16)));
  const h = IV.slice(); h[0] ^= 0x01010000n ^ BigInt(len);
  const pad = Buffer.concat([m, Buffer.alloc((128 - (m.length % 128 || 128)) % 128 + (m.length ? 0 : 128))]);
  for (let o = 0; o < pad.length; o += 128) {
    const w = Array.from({ length: 16 }, (_, i) => pad.readBigUInt64LE(o + i * 8)), v = [...h, ...IV], last = o + 128 >= pad.length;
    v[12] ^= BigInt(last ? m.length : o + 128); if (last) v[14] ^= M;
    const g = (a, b, c, d, x, y) => { v[a] = (v[a] + v[b] + x) & M; v[d] = R(v[d] ^ v[a], 32n); v[c] = (v[c] + v[d]) & M; v[b] = R(v[b] ^ v[c], 24n); v[a] = (v[a] + v[b] + y) & M; v[d] = R(v[d] ^ v[a], 16n); v[c] = (v[c] + v[d]) & M; v[b] = R(v[b] ^ v[c], 63n); };
    for (let i = 0; i < 12; i++) { const s = S[i % 10]; g(0, 4, 8, 12, w[s[0]], w[s[1]]); g(1, 5, 9, 13, w[s[2]], w[s[3]]); g(2, 6, 10, 14, w[s[4]], w[s[5]]); g(3, 7, 11, 15, w[s[6]], w[s[7]]); g(0, 5, 10, 15, w[s[8]], w[s[9]]); g(1, 6, 11, 12, w[s[10]], w[s[11]]); g(2, 7, 8, 13, w[s[12]], w[s[13]]); g(3, 4, 9, 14, w[s[14]], w[s[15]]); }
    for (let i = 0; i < 8; i++) h[i] ^= v[i] ^ v[i + 8];
  }
  const out = Buffer.alloc(64); h.forEach((x, i) => out.writeBigUInt64LE(x, i * 8)); return out.subarray(0, len);
}
function seal(pub64, text) {
  const pk = Buffer.from(pub64, 'base64'), raw = (k) => k.export({ type: 'spki', format: 'der' }).subarray(-32), them = crypto.createPublicKey({ key: Buffer.concat([Buffer.from('302a300506032b656e032100', 'hex'), pk]), type: 'spki', format: 'der' });
  const me = crypto.generateKeyPairSync('x25519'), epk = raw(me.publicKey), shared = crypto.diffieHellman({ privateKey: me.privateKey, publicKey: them });
  const key = bytes(core(words(shared), [0, 0, 0, 0], true)), m = Buffer.from(text), s = xsalsa(key, blake2b(Buffer.concat([epk, pk]), 24), 32 + m.length), c = Buffer.from(m.map((x, i) => x ^ s[32 + i]));
  return Buffer.concat([epk, poly(s.subarray(0, 32), c), c]).toString('base64');
}

// ---- GitHub, with the sign-in git has on this computer (it is asked for each time, never written down here)
function gitSignIn() {
  return new Promise((ok) => {
    const c = spawn('git', ['credential', 'fill'], { windowsHide: true, env: { ...process.env, GIT_TERMINAL_PROMPT: '0' } }); let t = '';
    const w = setTimeout(() => c.kill(), 120000); c.stdout.on('data', (d) => { t += d; }); c.stdin.on('error', () => {}); c.on('error', () => ok('')); c.on('close', () => { clearTimeout(w); ok(/^password=(.+)$/m.exec(t)?.[1]?.trim() || ''); });
    c.stdin.end('protocol=https\nhost=github.com\n\n');
  });
}
async function github(token, method, p, body) {
  const r = await fetch('https://api.github.com' + p, { method, headers: { Authorization: 'Bearer ' + token, Accept: 'application/vnd.github+json', 'User-Agent': 'DualForge-Studio' }, body: body && JSON.stringify(body), signal: AbortSignal.timeout(30000) });
  const t = await r.text(); let j = {}; try { j = JSON.parse(t); } catch { /* an empty answer */ }
  if (!r.ok) throw Object.assign(new Error('GitHub: ' + (j.message || r.status)), { status: r.status });
  return j;
}
async function secret(token, repo, name, value) {
  const k = await github(token, 'GET', `/repos/${repo}/actions/secrets/public-key`);
  await github(token, 'PUT', `/repos/${repo}/actions/secrets/${name}`, { encrypted_value: seal(k.key, value), key_id: k.key_id });
}
/** The web page of the repository, from its branch gh-pages. */
async function site(token, repo) {
  const now = await github(token, 'GET', `/repos/${repo}/pages`).catch((e) => { if (e.status !== 404) throw e; return null; });
  if (now) { if (now.source?.branch !== 'gh-pages') throw new Error('This repository already has another web page. I leave it as it is.'); return now.html_url; }
  return (await github(token, 'POST', `/repos/${repo}/pages`, { source: { branch: 'gh-pages', path: '/' } })).html_url;
}
module.exports = { newKey, lock, open, seal, blake2b, gitSignIn, github, secret, site };
