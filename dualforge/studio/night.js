'use strict';
// The night work: the fixes go on at a machine of GitHub's while the person's computer is off. `node night.js` is that machine's side
// (.github/workflows/night.yml); the Studio on the computer uses the functions at the end to hand them over and to take them back.
// The branch studio-state holds where everything stands (locked, only the person's own page and Studio can read it); the branch
// studio-night takes the person's orders, and every order starts the machine. It ends as soon as there is nothing left to do.
const crypto = require('crypto');
const fs = require('fs');
const os = require('os');
const path = require('path');
const box = require('./box');
const cloud = require('./cloud');

const STATE = 'studio-state', DESK = 'studio-night', ORDERS = 'dualforge/night/orders', PAGE = ['net.js', 'icon.png', 'inter.woff2'];
// GitHub hands a file out as text, and turns bytes that look like an old alphabet into another one: so what is locked is written in plain letters
const shut = (key, d) => Buffer.from(box.lock(key, d).toString('base64') + '\n'), plain = (b) => /^[\w+/=\s]+$/.test(b.toString('latin1')) ? Buffer.from(b.toString('latin1'), 'base64') : b, open = (key, b, raw) => box.open(key, plain(b), raw);
const orderName = () => `${ORDERS}/${Date.now()}-${crypto.randomBytes(3).toString('hex')}.json`;
const order = async (key, what, d, anew) => cloud.put(DESK, { ...(anew ? { 'dualforge/night/tools.txt': (await cloud.tools()) + '\n' } : {}), [orderName()]: JSON.stringify({ b: box.lock(key, { do: what, d: d || {} }).toString('base64') }) }, 'DualForge: an order for the night work', anew);
const read = async (key) => { const f = await cloud.take(STATE, 'state.bin'); return f?.['state.bin']?.length ? open(key, f['state.bin']) : null; };
const pages = (P) => Object.fromEntries(Object.entries(P).map(([n, b]) => [`pics/${n}.bin`, b]));
/** The page for the phone and the computer: the Studio's own page, told that it stands on the web. */
async function site(here, repo) {
  const files = Object.fromEntries(PAGE.map((f) => [f, fs.readFileSync(path.join(here, f))]));
  files['index.html'] = Buffer.from(fs.readFileSync(path.join(here, 'index.html'), 'utf8').replace('%KEY%', '').replace('%PHONE%', '1').replaceAll('%SERVER%', '').replace('%WEB%', '1').replaceAll('"/icon.png"', '"icon.png"').replaceAll('(/inter.woff2)', '(inter.woff2)').replace('"/manifest.json"', '"manifest.json"').replace('<!--NET-->', '<script src="net.js"></script>'));
  files['net.js'] = Buffer.from(files['net.js'].toString('utf8').replace('%REPO%', repo));
  files['index.html'] = Buffer.from(files['index.html'].toString('utf8').replace('src="net.js"', `src="net.js?v=${crypto.createHash('sha1').update(files['net.js']).digest('hex').slice(0, 10)}"`));   // (a browser keeps an old one for ten minutes, also when the page is loaded again)
  files['manifest.json'] = JSON.stringify({ name: 'DualForge Studio', short_name: 'DualForge', start_url: './', display: 'standalone', background_color: '#0b0e14', theme_color: '#0b0e14', icons: [{ src: 'icon.png', sizes: '512x512', type: 'image/png' }] }); files['.nojekyll'] = '\n';
  const was = await cloud.take('gh-pages').catch(() => null);
  if (was && Object.entries(files).every(([n, b]) => was[n] && Buffer.compare(was[n], Buffer.from(b)) === 0)) return;
  await cloud.put('gh-pages', files, 'DualForge Studio: the page for phone and computer');
}

// ---- the computer's side
/** Once: what GitHub needs goes into the repository's own safe, with the sign-in git has on this computer. */
async function setUp({ key, github, claude, repo, here, first }) {
  if (first && !(github && claude)) throw new Error('I need both lines.');
  if (github && !/^(github_pat_|ghp_)\w{20,}$/.test(github)) throw new Error('The first line is not a key of GitHub. It starts with github_pat_');
  if (claude && !/^sk-ant-oat[\w-]{40,}$/.test(claude.replace(/\s+/g, ''))) throw new Error('The second line is not the one from the Claude window. It starts with sk-ant-oat');
  const git = await box.gitSignIn(); if (!git) throw new Error('Git on this computer is not signed in to GitHub. Sign in once with GitHub Desktop, then press Finish again.');
  if (github) { const r = await box.github(github, 'GET', `/repos/${repo}`).catch(() => null); if (!r?.permissions?.push) throw new Error(`That GitHub key may not write to ${repo}. Make it again: choose “Only select repositories” and pick this one.`); }
  await box.secret(git, repo, 'NIGHT_KEY', key); if (github) await box.secret(git, repo, 'NIGHT_TOKEN', github); if (claude) await box.secret(git, repo, 'CLAUDE_CODE_OAUTH_TOKEN', claude.replace(/\s+/g, ''));
  if (github) await cloud.put(STATE, { 'door.bin': shut(key, { token: github }) }, 'DualForge: the page may come in', false, true);
  await site(here, repo); const page = await box.site(git, repo);
  for (let i = 0; i < 24 && !(await fetch(page, { signal: AbortSignal.timeout(8000) }).then((r) => r.ok, () => false)); i++) await new Promise((r) => setTimeout(r, 5000));   // a new page needs a minute until it is there
  return page;
}
async function hand(key, goods, papers, settings, film, here) {
  if (here) await site(here, settings.repo);
  const door = (await cloud.take(STATE, 'door.bin'))?.['door.bin']; if (!door) throw new Error('The set-up is not finished. Press “Change the sign-ins”.');
  const S = { models: settings.models, geminiFixEffort: settings.geminiFixEffort, geminiEffort: settings.geminiEffort, claudeEffort: settings.claudeEffort, minutes: settings.minutes, repo: settings.repo, toolsBranch: settings.toolsBranch };
  const old = await cloud.take(STATE, 'pics').catch(() => null) || {}, files = {}, now = pages(papers);
  for (const [n, b] of Object.entries(now)) files[n] = shut(key, b); for (const n of Object.keys(old)) if (!now[n]) files[n] = null;
  files['door.bin'] = shut(key, open(key, door)); files['state.bin'] = shut(key, { v: 1, home: 'github', at: Date.now(), since: Date.now(), seen: [], chain: 0, run: null, ...goods, settings: S, film, view: null });
  await cloud.put(STATE, files, 'DualForge: where everything stands', false, true); await order(key, 'go', {}, true);
}
/** Taken back: the machine on GitHub is told to put everything down first. */
async function back(key, tell = () => {}) {
  let s = await read(key); if (!s) throw new Error('I found nothing of yours on GitHub.');
  if (s.home === 'github' && s.run && Date.now() - s.at < 15 * 60000) {
    await order(key, 'stop'); const t0 = Date.now();
    while (s.home === 'github') { if (Date.now() - t0 > 6 * 60000) throw new Error('GitHub has not put your fixes down yet. Try again in a few minutes.'); tell(); await new Promise((r) => setTimeout(r, 8000)); s = await read(key); }
  }
  const pics = await cloud.take(STATE, 'pics') || {}, files = {}; for (const [n, b] of Object.entries(pics)) files[n.slice(5, -4)] = open(key, b, true).toString('base64');
  return { s, parcel: { all: true, list: s.list, paused: s.paused, memory: s.memory, lessons: s.lessons, files }, done: () => cloud.put(STATE, { 'state.bin': shut(key, { ...s, home: 'computer', run: null, at: Date.now() }) }, 'DualForge: back on the computer', false, true) };
}

// ---- GitHub's side
async function work() {
  const f = process.env.NIGHT_FILE, own = JSON.parse(fs.readFileSync(f, 'utf8')); fs.rmSync(f, { force: true });
  for (const k of ['key', 'token']) if (!own[k]) throw new Error('The set-up is not finished: open the Studio on the computer, “Fix the film”, “Go on without this computer”.');
  process.env.DUALFORGE_NIGHT = '1';
  const basic = Buffer.from('x-access-token:' + own.token).toString('base64'); console.log('::add-mask::' + basic);
  Object.assign(process.env, { GIT_CONFIG_COUNT: '1', GIT_CONFIG_KEY_0: 'http.https://github.com/.extraheader', GIT_CONFIG_VALUE_0: 'AUTHORIZATION: basic ' + basic });
  const cli = require('./cli'), media = require('./media'), D = fs.mkdtempSync(path.join(os.tmpdir(), 'night-')), t0 = Date.now(), log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
  let S = { repo: process.env.NIGHT_REPO, toolsBranch: process.env.NIGHT_TOOLS, models: {}, minutes: 30 };
  cloud.start(D, () => S);
  let st = await read(own.key); if (!st) return log('Nothing is laid down here.');
  S = { ...S, ...st.settings, claudePath: '', geminiPath: '' };
  // the two: Claude on the person's plan, Gemini with the repository's own keys, one after the other when one is used up for now
  if (own.claude) cli.own.claude = { CLAUDE_CODE_OAUTH_TOKEN: own.claude };
  const keys = (own.gemini || []).filter(Boolean), HOURS = 3600000; cli.own.gemini = { GEMINI_API_KEY: keys[0] || '' };
  const g = path.join(os.homedir(), '.gemini', 'antigravity-cli'); fs.mkdirSync(g, { recursive: true }); fs.writeFileSync(path.join(g, 'settings.json'), JSON.stringify({ modelProvider: 'gemini' }));
  // Which Gemini a free key may use is Google's choice and changes: ask each kind once, the strongest first, and work with the first that answers
  const names = (await cli.models(S).catch(() => [])).map((n) => n.split('\t')[0].trim()).filter((n) => /gemini/i.test(n)), kind = (n) => n.replace(/[- (]+(xhigh|high|medium|low)\)?$/i, ''), kinds = [...new Set(names.map(kind))], strong = (k) => names.find((n) => kind(n) === k && /[- (]high\)?$/i.test(n)) || names.find((n) => kind(n) === k);
  const real = cli.run, tired = {}, fresh = (k) => keys.map((_, i) => i).filter((i) => !(tired[k + i] > Date.now()));
  let gem = null;
  // what Google says about it, once each, without anything that looks like a key or a number of an account: a share for a minute comes back at once, one for a day does not
  const told = new Set(), said = (m, e) => { const t = String(e.message).replace(/https?:\S+/g, '').replace(/[\w-]{24,}/g, '...').replace(/\d{6,}/g, '...').replace(/\s+/g, ' ').slice(0, 260), k = kind(m || '') + e.kind; if (!told.has(k)) { told.add(k); log('  ' + (m || '') + ' says:', t); } };
  const wait_ = (e) => { const t = String(e.message), s = /(?:retry|try again|reset)\D{0,20}([\d.]+) ?s/i.exec(t); return /per ?day|daily/i.test(t) ? 4 * HOURS : /per ?minute/i.test(t) || (s && +s[1] < 120) ? 75000 : HOURS; };
  const ask = async (o, m) => {                                                    // every key in turn; one that has nothing left rests for an hour
    for (const i of fresh(kind(m || ''))) { cli.own.gemini = { GEMINI_API_KEY: keys[i] }; try { return await real({ ...o, model: m }); } catch (e) {
      if (!['limit', 'late'].includes(e.kind)) throw e; const w = wait_(e); if (e.kind === 'limit') said(m, e); tired[kind(m || '') + i] = Date.now() + w; if (e.kind === 'late') throw e; } }
    throw Object.assign(new Error('Google\'s free share for Gemini is used up for now.'), { kind: 'limit' });
  };
  const choose = async () => {
    const first = kinds.indexOf(st.freeAt > Date.now() - 24 * HOURS ? kind(st.free || '') : ''), L = first > 0 ? [...kinds.slice(first), ...kinds.slice(0, first)] : kinds;
    for (const k of L) if (fresh(k).length) try { await ask({ who: 'gemini', cwd: D, prompt: 'Answer with the one word: yes', mode: 'read', minutes: 1.5, settings: S }, strong(k)); gem = strong(k); if (gem !== st.free) st.freeAt = Date.now(); st.free = gem; log('Gemini works with', gem); return; } catch (e) { log(k, 'is not free here now:', e.kind || e.message.slice(0, 80)); said(strong(k), e); if (e.kind !== 'limit') for (const i in keys) tired[k + i] = Math.max(tired[k + i] || 0, Date.now() + (e.kind === 'late' ? 2 : 12) * HOURS); }
    gem = null;
  };
  cli.run = async (o) => {
    if (o.who !== 'gemini') return real(o);
    for (let k = 0; ; k++) { if (!gem) await choose(); if (!gem) throw Object.assign(new Error('Google\'s free share for Gemini is used up for now.'), { kind: 'limit' }); try { return await ask(o, gem); } catch (e) { if (e.kind !== 'limit' || k >= kinds.length) throw e; gem = null; } }
  };
  media.start(D, () => S);
  const fix = require('./fix'); fix.start(D, () => S); fix.bus.on('step', (t) => log(t));   // (which fix, which step, how it went: never what is in it, the log is public)
  for (const x of st.list) { if (x.ai && !x.understood) x.ai = false; }                     // (films are made on the person's computer)
  const pics = await cloud.take(STATE, 'pics') || {}, sent = {}, files = {}, sum = (b) => crypto.createHash('sha1').update(b).digest('hex');
  for (const [n, b] of Object.entries(pics)) { const t = open(own.key, b, true); files[n.slice(5, -4)] = t.toString('base64'); sent[n] = sum(t); }
  await fix.unpack({ all: true, list: st.list, paused: st.paused, memory: st.memory, lessons: st.lessons, files });   // (where nothing says that it was started, it is stopped)
  const seen = new Set(st.seen || []), troubles = st.troubles || []; let last = '', lastAt = 0, stop = false, calm = 0, film = null, moved = false;
  const save = async (over = {}) => {
    film = await fix.film().catch(() => film);
    const view = { ...fix.state(), away: null }, now = pages(fix.papers()), out = {};
    const body = JSON.stringify([view.paused, view.list.map(({ pct, machines, doing, ...x }) => x), [...seen], troubles, over]), beat = JSON.stringify(view.list.map((x) => [x.pct, x.machines]));
    if (Date.now() - lastAt < 240000 && (body + beat === last || (body === last.slice(0, body.length) && Date.now() - lastAt < 100000))) return;
    for (const [n, b] of Object.entries(now)) { const h = sum(b); if (sent[n] !== h) { out[n] = shut(own.key, b); sent[n] = h; } } for (const n of Object.keys(sent)) if (!now[n]) { out[n] = null; delete sent[n]; }
    st = { ...st, ...fix.goods(), seen: [...seen].slice(-300), troubles: troubles.slice(-5), settings: st.settings, film, view, gemini: gem, at: Date.now(), run: { since: t0 }, ...over };
    await cloud.put(STATE, { ...out, 'state.bin': shut(own.key, st) }, 'DualForge: where everything stands', false, true); if (last && body !== last.slice(0, body.length)) moved = true; last = body + beat; lastAt = Date.now();
  };
  const DO = { go: () => {}, stop: () => { stop = true; }, mark: (d) => fix.mark({ ...d, direct: true }), choose: (d) => fix.choose(d), decide: (d) => fix.decide(d), bundle: (d) => fix.bundle(d), pause: () => fix.pause(true), start: () => fix.pause(false) };
  const orders = async () => {
    const L = await cloud.take(DESK, ORDERS, (p) => seen.has(path.basename(p)) || !p.endsWith('.json') || +path.basename(p).split('-')[0] < st.since - 3600000) || {};
    for (const p of Object.keys(L).sort()) {
      const id = path.basename(p); seen.add(id);
      try { const o = open(own.key, Buffer.from(JSON.parse(L[p].toString('utf8')).b, 'base64')); if (!Object.hasOwn(DO, o.do)) throw new Error('I don\'t know this order.'); log('an order:', o.do); await DO[o.do](o.d || {}); calm = 0; }
      catch (e) { troubles.push({ id, at: Date.now(), text: e.message }); log('an order that did not work'); }
    }
  };
  const busy = () => fix.busy() || fix.working();
  if (st.home !== 'github') { log('Everything is on the computer.'); return end(0); }
  log(`${st.list.length} fixes, ${keys.length} Gemini keys, Claude ${own.claude ? 'is there' : 'is not signed in'}`);
  const door = (await cloud.take(STATE, 'door.bin').catch(() => null))?.['door.bin']; if (door && plain(door) === door) await cloud.put(STATE, { 'door.bin': shut(own.key, open(own.key, door)) }, 'DualForge: the page may come in', false, true).catch((e) => log(e.message));
  await site(__dirname, S.repo).catch((e) => log('the page was not renewed:', e.message));
  for (;;) {
    try { await orders(); await save(); } catch (e) { log('GitHub did not take it, once more soon:', e.message.slice(0, 200)); }
    if (stop) { await fix.hush(); fix.rest(); await save({ home: 'computer', run: null }); log('Put down for the computer.'); return end(0); }
    calm = busy() ? 0 : calm + 1;
    if (fix.isPaused() && calm > 2) { await save({ run: null }); log('It is stopped. Nothing is asked of anybody until the person presses Start.'); return end(0); }
    if (calm > 8) { await save({ run: null }); log('Nothing left to do.'); return end(0); }                       // (a few minutes more, in case the person has just seen something)
    if (Date.now() - t0 > (+process.env.NIGHT_HOURS || 4.9) * HOURS) {
      fix.rest(); for (let i = 0; fix.busy() && i < 80; i++) await new Promise((r) => setTimeout(r, 15000)); await fix.hush();
      const chain = moved ? 0 : (st.chain || 0) + 1; await save({ run: null, chain });
      if (!fix.isPaused() && chain < (fix.waiting() ? 40 : 3)) await order(own.key, 'go'); log('My time is up; the next machine goes on.'); return end(0);
    }
    await new Promise((r) => setTimeout(r, +process.env.NIGHT_EVERY || 20000));
  }
  function end(code) { process.exit(code); }
}
module.exports = { setUp, hand, back, read, site };
if (require.main === module) work().catch((e) => { console.error(e.message); process.exit(1); });
