'use strict';
// The Studio's page on the web (GitHub Pages), for the phone and any computer. There is no server behind it: it reads where everything
// stands from the branch studio-state and lays the person's orders on the branch studio-night, which wakes the machine at GitHub.
// Everything there is locked. The key came once with the link (after the #, which no browser sends anywhere) and stays on this device.
const NET = (() => {
  const REPO = 'BagiTheKing/two-worlds-bot', API = 'https://api.github.com/repos/' + REPO, RAW = 'https://raw.githubusercontent.com/' + REPO + '/', ORDERS = 'dualforge/night/orders/';
  const keep = { get: (k) => { try { return localStorage.getItem('night.' + k) || ''; } catch { return ''; } }, set: (k, v) => localStorage.setItem('night.' + k, v) };
  const from64 = (t) => Uint8Array.from(atob(t.replace(/-/g, '+').replace(/_/g, '/')), (c) => c.charCodeAt(0));
  const to64 = (b) => { let s = ''; for (let i = 0; i < b.length; i += 8192) s += String.fromCharCode(...b.subarray(i, i + 8192)); return btoa(s); };
  let K = '', key = null, token = '', st = null, tag = '', asked = 0;
  const imported = async () => key ||= await crypto.subtle.importKey('raw', from64(K), 'AES-GCM', false, ['encrypt', 'decrypt']);
  const read = async (r) => open(from64((await r.text()).trim()));                 // (written in plain letters: GitHub alters bytes it takes for text)
  const open = async (b) => new Uint8Array(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: b.subarray(0, 12) }, await imported(), b.subarray(12)));
  const pass = async (b, S) => new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new S('gzip'))).arrayBuffer());
  const unzip = async (b) => JSON.parse(new TextDecoder().decode(await pass(b, DecompressionStream)));
  async function lock(o) { const iv = crypto.getRandomValues(new Uint8Array(12)), c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, await imported(), await pass(new TextEncoder().encode(JSON.stringify(o)), CompressionStream))), r = new Uint8Array(12 + c.length); r.set(iv); r.set(c, 12); return r; }
  const gh = (p, o = {}) => fetch(API + p, { cache: 'no-store', ...o, headers: { ...(token ? { Authorization: 'Bearer ' + token } : {}), Accept: 'application/vnd.github.raw+json', ...o.headers } }).catch(() => { throw new Error('No internet, or GitHub can\'t be reached.'); });
  const bad = (r) => new Error(r.status === 401 ? 'GitHub does not take this page\'s key any more (they end after a while). On the computer: “Fix the film”, “Change the sign-ins”.' : 'GitHub answered ' + r.status + '. Try again in a minute.');

  async function start() {
    const m = /[#&]k=([\w-]{43})/.exec(location.hash);
    if (m) { if (m[1] !== keep.get('key')) { keep.set('key', m[1]); keep.set('token', ''); } history.replaceState(null, '', location.pathname); }
    K = keep.get('key'); token = keep.get('token');
    if (!K) throw new Error('This page needs its key once. On the computer, open the Studio, “Fix the film”, and scan the code there with this phone (or press “Open the page” there).');
    if (!token) await door();
  }
  async function door() {
    token = ''; const r = await gh('/contents/door.bin?ref=studio-state'); if (!r.ok) throw new Error('The set-up on the computer is not finished yet.');
    if (!window.DecompressionStream) throw new Error('This browser is too old for the page. Update the phone\'s system, or use another browser (Chrome, or Safari from iOS 16.4).');
    let b; try { b = await read(r); } catch { throw new Error('The lock did not open with the key of this link. Scan the code on the computer again. (Key ' + K.slice(0, 3) + '…)'); }
    token = (await unzip(b)).token;
    keep.set('token', token);
  }
  async function state(now) {
    if (st && !now && Date.now() - asked < 8000) return st;
    asked = Date.now(); let r = await gh('/contents/state.bin?ref=studio-state', { headers: tag ? { 'If-None-Match': tag } : {} });
    if (r.status === 401) { await door(); r = await gh('/contents/state.bin?ref=studio-state'); }
    if (r.status === 304) return st; if (r.status === 404) throw new Error('Nothing is at GitHub yet. On the computer, press “Go on without this computer”.'); if (!r.ok) throw bad(r);
    tag = r.headers.get('ETag') || ''; st = await unzip(await read(r)); return st;
  }

  // ---- orders: sent, and shown as done until the machine has taken them
  const sent = () => { try { return JSON.parse(keep.get('sent') || '[]'); } catch { return []; } };
  async function order(what, d, show) {
    const s = await state(true); if (s.home !== 'github') throw new Error('Your fixes are on the computer now. Go on there, or hand them over to GitHub again.');
    const id = Date.now() + '-' + [...crypto.getRandomValues(new Uint8Array(3))].map((x) => x.toString(16).padStart(2, '0')).join('') + '.json', b = to64(await lock({ do: what, d }));
    for (let i = 0; ; i++) {
      const r = await gh('/contents/' + ORDERS + id, { method: 'PUT', body: JSON.stringify({ message: 'DualForge: an order for the night work', branch: 'studio-night', content: btoa(JSON.stringify({ b })) }) });
      if (r.ok) break; if (i > 4 || ![409, 500, 502, 503].includes(r.status)) throw bad(r); await new Promise((k) => setTimeout(k, 800 * 2 ** i));
    }
    keep.set('sent', JSON.stringify([...sent(), { id, what, at: Date.now(), ...show }].slice(-40)));
  }
  const NEXT = { keep: { stage: 'final', queued: true }, change: { stage: 'noted' }, stop: { stage: 'stopped', why: 'You stopped it.' }, choose: { stage: 'noted' } };
  async function fixes() {
    const s = await state(), seen = new Set(s.seen || []), wait = sent().filter((o) => !seen.has(o.id) && Date.now() - o.at < 86400000), v = s.view || { list: [] }, had = sent().length;
    for (const t of s.troubles || []) if (sent().some((o) => o.id === t.id)) setTimeout(() => say(t.text, true));
    if (had !== wait.length) keep.set('sent', JSON.stringify(wait));
    let list = (s.view ? v.list : s.list.map((x) => ({ ...x, pct: x.pct || 0, talk: x.talk || [] }))).map((x) => ({ ...x }));
    let paused = v.paused ?? s.paused ?? true; const building = [];
    for (const o of wait) {
      if (o.power !== undefined) { paused = o.power; continue; } if (o.chapter) { paused = false; building.push(o.chapter); continue; }
      if (o.mark) { list.unshift({ id: o.id, talk: [], pct: 0, stage: 'noted', at: o.at, since: o.at, doing: 'sent to GitHub', ...o.mark }); continue; }
      const x = list.find((y) => y.id === o.fix); if (!x) continue;
      if (o.what === 'drop') { list = list.filter((y) => y !== x); continue; }
      delete x.why; Object.assign(x, o.what === 'go' ? { stage: x.back || 'scout' } : NEXT[o.what], { since: o.at, doing: 'sent to GitHub' });
    }
    return { list, paused, building, left: v.left, writer: '', clips: [], away: null, web: { gemini: s.gemini || '', home: s.home, run: s.run, at: s.at, wait: wait.length, asked: wait.at(-1)?.at, busy: !paused && list.some((x) => !['choose', 'noted', 'ready', 'kept', 'stopped'].includes(x.stage)) } };
  }

  // ---- films and pictures
  const films = new Map(), pics = new Map();
  async function video(b, f, at) {
    const u = RAW + (at || encodeURIComponent(b)) + '/' + f;
    if (!films.has(u)) films.set(u, (async () => {
      const box = 'caches' in window && at ? await caches.open('films').catch(() => null) : null; let r = await box?.match(u); const old = !!r;
      r ||= await fetch(u); if (!r.ok) throw new Error('The video did not come through. Try again.');
      const all = +r.headers.get('Content-Length') || 0, parts = []; let n = 0, told = 0; const rd = r.body.getReader();
      for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; if (!old && n - told > 4e6) { told = n; say(`Bringing the video: ${Math.round(n / 1e6)}${all > n ? ' of ' + Math.round(all / 1e6) : ''} MB`); } }
      const blob = new Blob(parts, { type: 'video/mp4' }); if (box && !old) box.put(u, new Response(blob)).catch(() => {});
      return URL.createObjectURL(blob);
    })().catch((e) => { films.delete(u); throw e; }));
    return films.get(u);
  }
  async function pic(id, n, v) {
    const k = id + '/' + n + '?' + v;
    if (!pics.has(k)) pics.set(k, (async () => { const r = await gh(`/contents/pics/${id}/${n}.bin?ref=studio-state`); if (!r.ok) throw bad(r); return URL.createObjectURL(new Blob([await read(r)], { type: 'image/jpeg' })); })().catch((e) => { pics.delete(k); throw e; }));
    return pics.get(k);
  }
  const name = async (c) => (await state()).film?.chapters.find((y) => y.id === c)?.name || c;
  const DO = {
    '/api/start': async () => { await start(); return { version: 'on the web', settings: { repo: REPO, models: {}, folders: [], projects: [] }, folder: null, presets: [], lists: { claude: [], gemini: [] } }; },
    '/api/jobs': async () => ({ jobs: [], total: { claude: { calls: 0, read: 0, wrote: 0, usd: 0 }, gemini: { calls: 0, read: 0, wrote: 0, usd: 0 } } }), '/api/chats': async () => [], '/api/models': async () => [],
    '/api/fix': fixes,
    '/api/fix/film': async () => { const f = (await state()).film; if (!f) throw new Error('The list of episodes is not there yet. It comes with the first sign from GitHub.'); return f; },
    '/api/fix/video': async (q) => ({ url: await video(q.get('b'), q.get('f') || 'episode.mp4', q.get('at')) }),
    '/api/fix/timeline': async (q) => { const r = await fetch(RAW + encodeURIComponent(q.get('b')) + '/timeline.json'); if (!r.ok) throw new Error('This version has no timing file.'); const t = await r.json(); return { beats: t.beats || {}, lines: (t.lines || []).map(({ who, text, start, end }) => ({ who, text, start, end })) }; },
    '/api/fix/mark': async (d) => order('mark', { ...d, ai: false }, { mark: { chapter: d.chapter, name: await name(d.chapter), from: d.from, to: d.to, words: d.words } }),
    '/api/fix/choose': (d) => order('choose', d, { fix: d.id }), '/api/fix/decide': (d) => order('decide', d, { fix: d.id, what: d.what }), '/api/night/wake': () => order('go', {}),
    '/api/fix/pause': (d) => order(d.on ? 'pause' : 'start', {}, { power: !!d.on }), '/api/fix/bundle': (d) => order('bundle', d, { chapter: d.chapter }),
  };
  async function api(p, body) { const [a, q] = p.split('?'), f = DO[a]; if (!f) throw new Error('This can only be done on the computer.'); return f(body || new URLSearchParams(q)); }
  return { api, pic };
})();
