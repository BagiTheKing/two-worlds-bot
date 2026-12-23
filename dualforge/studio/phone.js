'use strict';
// Your phone as a second screen of this Studio: the same page over your home Wi-Fi, only for phones you have paired with a code.
const fs = require('fs');
const os = require('os');
const path = require('path');
const crypto = require('crypto');
const sha = (x) => crypto.createHash('sha256').update(x).digest('hex');
let F, phones = [], code = null, misses = 0;

function start(dir) { F = path.join(dir, 'phones.json'); try { phones = JSON.parse(fs.readFileSync(F, 'utf8')); } catch { phones = []; } }
const save = () => fs.writeFileSync(F, JSON.stringify(phones), { mode: 0o600 });
function address() {
  const all = Object.entries(os.networkInterfaces()).flatMap(([n, L]) => L.filter((a) => a.family === 'IPv4' && !a.internal).map((a) => ({ n, ip: a.address })));
  const away = (a) => /^100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])\./.test(a.ip);                 // Tailscale's own range: works away from home too
  const good = (a) => (/^192\.168\./.test(a.ip) ? 0 : /^10\./.test(a.ip) ? 1 : /^172\.(1[6-9]|2\d|3[01])\./.test(a.ip) ? 2 : 9) + (/virtual|vmware|vethernet|docker|wsl|vbox|br-|tailscale/i.test(a.n) ? 5 : 0);
  const L = all.sort((a, b) => good(a) - good(b)), home = L.find((a) => !away(a)), far = L.find(away);
  return [home && { ip: home.ip, away: false }, far && { ip: far.ip, away: true }].filter(Boolean);
}
function newCode() {                                                               // good for ten minutes and for one phone
  const A = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
  code = { text: Array.from({ length: 8 }, () => A[crypto.randomInt(A.length)]).join(''), until: Date.now() + 600000 }; misses = 0;
  return code.text;
}
function pair(text, name) {
  if (!code || Date.now() > code.until) throw new Error('This code is no longer good. Ask for a new one.');
  const a = Buffer.from(sha(String(text).toUpperCase().replace(/[^A-Z0-9]/g, ''))), b = Buffer.from(sha(code.text));
  if (!crypto.timingSafeEqual(a, b)) { if (++misses >= 8) code = null; throw new Error('That is not the code.'); }
  code = null;
  const t = crypto.randomBytes(24).toString('base64url');
  phones.push({ id: crypto.randomBytes(4).toString('hex'), hash: sha(t), name: /iPhone|iPad|Android/.exec(name || '')?.[0] || 'Phone', at: Date.now() }); save();
  return t;
}
const known = (cookie) => { const t = /(?:^|;\s*)studio=([\w-]+)/.exec(cookie || '')?.[1]; return t ? phones.find((p) => p.hash === sha(t)) : null; };
const list = () => phones.map(({ id, name, at }) => ({ id, name, at }));
function forget(id) { phones = phones.filter((p) => p.id !== id); save(); }

/** A QR code (bytes, level L, versions 1 to 5) as rows of 0 and 1. */
function qr(text) {
  const d = Buffer.from(text), cap = [19, 34, 55, 80, 108], ec = [7, 10, 15, 20, 26], v = cap.findIndex((c) => d.length <= c - 2) + 1;
  if (!v) throw new Error('Too long for a small code.');
  const n = 17 + 4 * v, bits = [], push = (x, k) => { for (let i = k - 1; i >= 0; i--) bits.push((x >> i) & 1); };
  push(4, 4); push(d.length, 8); for (const b of d) push(b, 8);
  const total = cap[v - 1] * 8; push(0, Math.min(4, total - bits.length)); while (bits.length % 8) bits.push(0);
  for (let i = 0; bits.length < total; i++) push(i % 2 ? 17 : 236, 8);
  const W = []; for (let i = 0; i < bits.length; i += 8) W.push(parseInt(bits.slice(i, i + 8).join(''), 2));
  const mul = (a, b) => { let r = 0; for (; b; b >>= 1) { if (b & 1) r ^= a; a = (a << 1) ^ (a & 128 ? 285 : 0); } return r; };
  let g = [1], root = 1; for (let i = 0; i < ec[v - 1]; i++) { const q = [...g, 0]; g.forEach((c, k) => { q[k + 1] ^= mul(c, root); }); g = q; root = mul(root, 2); }
  const rem = [...W, ...Array(ec[v - 1]).fill(0)]; for (let i = 0; i < W.length; i++) { const f = rem[i]; if (f) g.forEach((c, k) => { rem[i + k] ^= mul(c, f); }); }
  const data = [...W, ...rem.slice(W.length)].flatMap((x) => Array.from({ length: 8 }, (_, i) => (x >> (7 - i)) & 1));
  const m = Array.from({ length: n }, () => Array(n).fill(null)), set = (r, c, x) => { if (r >= 0 && c >= 0 && r < n && c < n) m[r][c] = x ? 1 : 0; };
  for (const [r0, c0] of [[0, 0], [0, n - 7], [n - 7, 0]]) for (let r = -1; r < 8; r++) for (let c = -1; c < 8; c++) { const k = Math.max(Math.abs(r - 3), Math.abs(c - 3)); set(r0 + r, c0 + c, k !== 2 && k !== 4); }
  if (v > 1) for (let r = -2; r < 3; r++) for (let c = -2; c < 3; c++) set(n - 7 + r, n - 7 + c, Math.max(Math.abs(r), Math.abs(c)) !== 1);
  for (let i = 8; i < n - 8; i++) { set(6, i, i % 2 === 0); set(i, 6, i % 2 === 0); }
  const fmt = '111011111000100';                                                  // level L, mask 0
  for (let i = 0; i < 15; i++) { const x = +fmt[i]; if (i < 6) set(8, i, x); else if (i === 6) set(8, 7, x); else if (i === 7) set(8, 8, x); else if (i === 8) set(7, 8, x); else set(14 - i, 8, x); if (i < 7) set(n - 1 - i, 8, x); else set(8, n - 15 + i, x); }
  set(n - 8, 8, 1);
  let k = 0, up = true;
  for (let c = n - 1; c > 0; c -= 2) { if (c === 6) c--; for (let i = 0; i < n; i++) { const r = up ? n - 1 - i : i; for (const cc of [c, c - 1]) if (m[r][cc] === null) m[r][cc] = (data[k++] || 0) ^ ((r + cc) % 2 === 0 ? 1 : 0); } up = !up; }
  return m.map((r) => r.join(''));
}
const PAIR = (why, server) => `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>DualForge Studio</title><link rel="manifest" href="/manifest.json"><link rel="apple-touch-icon" href="/icon.png">
<body style="font:17px/1.5 system-ui;background:#0b0e14;color:#e6ecf8;padding:32px 22px;max-width:420px;margin:auto"><h1 style="font-size:23px">Link this phone</h1><p>${server ? 'On a phone that is already linked, open Settings and press "Link a phone", or type <b>sudo studio link</b> on the server.' : 'On the computer, open the Studio\'s Settings and press "Link a phone".'} Write the code here.</p>${why ? `<p style="color:#f87171">${why}</p>` : ''}
<form method="post" action="/pair"><input name="code" aria-label="Code" autocomplete="off" autocapitalize="characters" autofocus style="font:26px ui-monospace,monospace;letter-spacing:4px;width:100%;box-sizing:border-box;padding:12px;border-radius:10px;border:1px solid #2a3550;background:#151b29;color:inherit"><button style="font:inherit;font-weight:650;margin-top:14px;width:100%;padding:13px;border:0;border-radius:10px;background:#a78bfa;color:#120a26">Link it</button></form>`;
module.exports = { start, address, newCode, pair, known, list, forget, qr, PAIR };
