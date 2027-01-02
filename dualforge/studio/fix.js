'use strict';
// "Fix the film": the person marks a wrong moment and says what is wrong. Gemini understands it and films an AI version; the
// person picks one. That is a noted correction. All noted corrections of an episode are ONE job: Gemini reads them together with the code
// and the film's memory; Claude plans all of them in one short message; Gemini writes the code; GitHub renders; Gemini looks at its own
// pictures; Claude marks all of them in one short message; Gemini corrects; the person decides. Nothing runs while it is stopped (pause).
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { EventEmitter } = require('events');
const cli = require('./cli');
const cloud = require('./cloud');
const media = require('./media');

const bus = new EventEmitter();
const AT_WORK = ['understand', 'scout', 'plan', 'build', 'look', 'judge', 'learn'];                 // one of the two is busy with it
const MID = ['around', 'plan', 'build', 'stills', 'look', 'motion', 'judge', 'learn'];            // a job whose code is being changed: one at a time in each episode
const CLOUD = ['around', 'stills', 'motion', 'final'];                                         // the render machines have it
const LOOKS = 2, JUDGES = 2, PASSES = 5, CLAUDE = 5, AGAIN = [0.3, 2, 10, 30];                     // CLAUDE: the most messages one job may ever cost; AGAIN: minutes until it tries by itself again
const REFUSED = /auto-denied|no output produced|headless mode cannot prompt/i;
let DIR, F, settings, list = [], talking = null, run = cli.run, every = 15000;

function start(dir, getSettings) {
  DIR = path.join(dir, 'fix'); F = path.join(DIR, 'list.json'); settings = getSettings;
  fs.mkdirSync(DIR, { recursive: true });
  try { list = JSON.parse(fs.readFileSync(F, 'utf8')); } catch { list = []; }
  list = modern(list); try { paused = JSON.parse(fs.readFileSync(PAUSE(), 'utf8')).paused !== false; } catch { paused = true; }
  try { away = JSON.parse(fs.readFileSync(AWAY(), 'utf8')); } catch { away = null; }
  setInterval(tick, every).unref(); setTimeout(tick, 2000).unref();
}
function save() { fs.writeFileSync(F + '.tmp', JSON.stringify(list)); fs.renameSync(F + '.tmp', F); bus.emit('fix'); }
// how far a fix is, in per cent: every step has its share, and inside a step the clock (or GitHub's machines) moves it. It never goes back,
// also when the two send it round once more.
const SHARE = { understand: [2, 8, 2], choose: [10, 10, 1], noted: [0, 0, 1], scout: [2, 8, 8], around: [8, 12, 4], plan: [12, 20, 4], build: [20, 45, 25], stills: [45, 52, 12], look: [52, 56, 5], motion: [56, 86, 50], judge: [86, 92, 4], learn: [92, 97, 4], final: [2, 99, 40] };
function progress(x) {
  if (x.stage === 'ready' || x.stage === 'kept') return 100;
  let [a, b, mins] = x.stage === 'around' && !x.understood ? [0, 2, 2] : SHARE[x.stage] || [0, 0, 1];
  if (x.judges && ['build', 'motion', 'judge'].includes(x.stage)) { a = 86; b = 92; }          // the round after Claude's mark
  if (x.queued) return Math.max(a, x.pct || 0);
  const M = x.machines, k = M?.of ? 0.1 + 0.8 * M.done / M.of : 1 - Math.exp(-(Date.now() - x.since) / 60000 / mins);
  return Math.min(99, Math.round(Math.max(x.pct || 0, a + (b - a) * k)));
}
const get = (id) => { const x = list.find((y) => y.id === id); if (!x) throw new Error('I can\'t find that fix.'); return x; };
const place = (x, ...p) => path.join(DIR, x.id, ...p);
const say = (x, who, text) => { x.talk.push({ who, text: String(text).slice(0, 4000), at: Date.now() }); save(); };
const to = (x, stage) => { x.pct = progress(x); if (stage === 'understand') x.pct = 0; delete x.machines; x.stage = stage; x.since = Date.now(); if (stage === 'ready') { x.built = x.since; if (x.began) { x.took = x.since - x.began; delete x.began; } } if (stage === 'scout' || stage === 'build') x.began ||= x.since; delete x.why; delete x.retryAt; save(); setTimeout(tick, 50); };
const bullets = (L) => [].concat(L || []).map((y) => '- ' + (typeof y === 'string' ? y : y.what + (y.fix ? ' -> ' + y.fix : ''))).join('\n');

// ---- the film
async function film() {
  const f = await cloud.chapters();
  return { ...f, chapters: f.chapters.map((c) => ({ ...c, ...now(c) })) };
}
/** The chapter as it stands now: every final render goes into the last kept episode, so the last one put in is the episode. */
function now(c) { const K = list.filter((x) => x.chapter === c.id && x.stage === 'kept' && x.from0 === c.sha), v = [...K].sort((a, b) => b.since - a.since)[0], k = [...K].sort(newer)[0]; return { sha0: c.sha, ...(v ? { video: v.result, at: v.version, sha: k.sha, branch: 'fix/' + k.id, kept: true } : {}) }; }
const age = (x) => x.built || x.since, newer = (a, b) => age(b) - age(a);
/** The fixes of a chapter stand on each other, in a row: the newest that is built holds the code of all before it. The person may judge them later. */
const tip = (x, c) => list.filter((y) => y !== x && y.chapter === x.chapter && ['ready', 'final', 'kept', 'noted'].includes(y.stage) && y.sha && y.version && y.from0 === c.sha0).sort(newer)[0];   // (built, then marked once more: its code still counts)
const upon = (x, t) => ({ base: t.sha, video: t.result, at0: t.version, branch: 'fix/' + t.id, over: [...new Set([t.id, ...(t.over || [])])].filter((y) => y !== x.id) });
async function chapter(id) { const f = await film(), c = f.chapters.find((y) => y.id === id); if (!c) throw new Error('I don\'t know that episode.'); return { film: f, c }; }
/** The spoken lines of the whole chapter and the beats round the moment, so that nobody has to guess what happens there. */
function around(tl, a, b) {
  const near = (s, e) => e > a - 12 && s < b + 12, t = (n) => Number(n).toFixed(2);
  const L = (tl.lines || []).map((l) => `${t(l.start)}-${t(l.end)} ${l.who} says: "${l.text}"`);
  const B = Object.entries(tl.beats || {}).filter(([, v]) => Array.isArray(v) && near(v[0], v[1])).map(([k, v]) => `${t(v[0])}-${t(v[1])} beat "${k}"`);
  return [...B, ...L].join('\n') || '(no spoken line there)';
}

// ---- what the person does
const picture = (d) => { const m = /^data:image\/jpeg;base64,([A-Za-z0-9+/=]+)$/.exec(d || ''); return m ? Buffer.from(m[1], 'base64') : null; };
async function mark(d) {
  const { c } = await chapter(d.chapter), words = String(d.words || '').trim();
  if (words.length < 4) throw new Error('Say in a few words what is wrong there.');
  const snap = (n) => Math.round(Number(n) * 24) / 24, from = Math.max(0, snap(d.from)), end = Math.min(c.end, snap(d.to));
  if (!(end - from >= 0.5)) throw new Error('That moment is too short. Give it at least half a second.');
  if (end - from > 12) throw new Error('That is a long moment. Mark 12 seconds at most; mark the rest as a second one.');
  const pic = picture(d.sheet); if (!pic) throw new Error('I could not take the pictures of that moment. Play it once, then mark it again.');
  const id = `${c.id}-${String(Math.round(from * 10)).padStart(4, '0')}-${crypto.randomBytes(2).toString('hex')}`;
  const x = { id, chapter: c.id, name: c.name, from, to: end, words: words.slice(0, 3000), circled: !!d.circled, stage: d.direct || d.ai === false ? 'noted' : 'around', since: Date.now(), ai: d.ai !== false && !d.direct, ...(d.direct ? { direct: true } : {}), talk: [], at: Date.now(), round: 0, looks: 0, judges: 0, from0: c.sha0, base: c.sha, video: c.video, branch: c.branch, look: c.look, prep: c.prep };
  fs.mkdirSync(place(x), { recursive: true }); fs.writeFileSync(place(x, 'before.jpg'), pic);
  list.unshift(x); say(x, 'you', words); tick();
  return { id };
}
/** Another AI version: with a wish, with other words, or starting from the episode's own picture. */
function again(d) {
  const x = get(d.id);
  if (!['choose', 'understand'].includes(x.stage)) throw new Error('This one is past the AI version.');
  const wish = String(d.wish || '').trim();
  if (wish) { say(x, 'you', wish); x.wish = wish; return to(x, 'understand'); }
  if (d.prompt) x.prompt = String(d.prompt).slice(0, 6000);
  shoot(x, !!d.ours, d.first); to(x, 'choose');
}
function shoot(x, ours, first) {
  const refs = [];
  if (ours) { const p = picture(first); if (!p) throw new Error('I could not take the first picture of that moment.'); refs.push(media.keep(p, 'jpg')); }
  media.add({ kind: 'video', with: 'plan', prompt: x.prompt, title: `${x.name}, ${clock(x.from)}`, seconds: 8, shape: '16:9', refs, start: ours, fix: x.id });
}
const clock = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
/** The person chose a clip (or none): now it is a noted correction like the others, and waits for the one job that builds them all. */
function choose(d) {
  const x = get(d.id);
  if (!['choose', 'noted'].includes(x.stage)) throw new Error('This one is being built already.');
  const pic = d.clip ? picture(d.sheet) : null;
  if (d.clip && !pic) throw new Error('I could not take the pictures of that clip. Play it once, then choose it again.');
  if (pic) fs.writeFileSync(place(x, 'wish.jpg'), pic); else fs.rmSync(place(x, 'wish.jpg'), { force: true });
  x.clip = d.clip || null; x.liked = String(d.words || '').trim().slice(0, 2000);
  if (x.liked) say(x, 'you', x.liked);
  to(x, 'noted');
}
async function decide(d) {
  const x = get(d.id), note = String(d.note || '').trim();
  if (d.what === 'drop') {                                                                      // a job thrown away gives back the corrections it was made of
    if (talking === x) { x.halt = true; cli.kill(x.child); } cloud.leave(place(x, 'code')).catch(() => {});
    for (const [i, y] of (x.parts || []).entries()) { fs.mkdirSync(place(y), { recursive: true }); for (const [a, b] of [['m', 'before'], ['w', 'wish']]) if (fs.existsSync(place(x, `${a}${i + 1}.jpg`))) fs.copyFileSync(place(x, `${a}${i + 1}.jpg`), place(y, b + '.jpg')); }
    list = [...(x.parts || []), ...list.filter((y) => y !== x)]; save(); fs.rmSync(place(x), { recursive: true, force: true }); return;
  }
  if (d.what === 'stop') { if (talking === x) { x.halt = true; cli.kill(x.child); } else if (x.stage !== 'stopped') { delete x.retryAt; x.back = x.stage; x.stage = 'stopped'; x.why = 'You stopped it.'; save(); } return; }
  if (d.what === 'go') { if (x.stage !== 'stopped') return; delete x.halt; x.spent = 0; const b = x.back || 'scout'; if (b === 'final') x.queued = true; else if (CLOUD.includes(b)) await order(x, b); return to(x, b); }
  if (x.stage !== 'ready') throw new Error('The Blender version is not ready yet.');
  if (d.what === 'keep') { to(x, 'final'); x.pct = 0; x.queued = true; save(); return; }
  if (d.what === 'change') {
    if (note.length < 4) throw new Error('Say what should still change.'); say(x, 'you', note); x.notes = [...(x.notes || []), note];
    if (!x.job) { to(x, 'noted'); return; }
    const n = Math.max(0, ...x.marks.map((m) => m.n)) + 1; x.marks.push({ n, from: x.from, to: x.to, words: note, late: true });
    Object.assign(x, { todo: [{ n, what: note }], todoBy: 'you', looks: 0, judges: 0, passes: 0, blank: 0, spent: 0, open: [] }); to(x, 'build'); x.pct = 0; save(); return;
  }
  throw new Error('I don\'t know that button.');
}

// ---- Stop and Start: one switch for everything. Stopped, neither of the two is asked anything, on this computer and at GitHub.
let paused = true;
const PAUSE = () => path.join(DIR, 'paused.json');
async function pause(on) { paused = !!on; fs.writeFileSync(PAUSE(), JSON.stringify({ paused })); if (paused) await hush(); save(); setTimeout(tick, 50); }

// ---- one job for one episode: everything noted there, and everything built there one by one before, goes into the same hands at once
async function bundle(d) {
  const { c } = await chapter(d.chapter), note = String(d.note || '').trim().slice(0, 3000);
  if (list.some((y) => y.job && y.chapter === c.id && !['ready', 'kept'].includes(y.stage))) throw new Error(`${c.name} is being built already. What you mark now goes into its next job.`);
  const parts = list.filter((y) => y.chapter === c.id && ['noted', 'ready'].includes(y.stage)).sort((a, b) => a.from - b.from);
  if (!parts.length && note.length < 4) throw new Error('Nothing is noted for this episode yet.');
  const it = { id: '', chapter: c.id }, t = tip(it, c), id = `${c.id}-all-${crypto.randomBytes(2).toString('hex')}`, marks = [];
  const x = { id, job: true, chapter: c.id, name: c.name, words: note, stage: 'scout', whole: { who: 'the episode', end: Math.round(c.end * 24) / 24 }, talk: [], at: Date.now(), since: Date.now(), round: 0, looks: 0, judges: 0, passes: 0, did: [], from0: c.sha0, look: c.look, prep: c.prep, ...(t ? upon(it, t) : { base: c.sha, video: c.video, at0: c.at, branch: c.branch, over: [] }) };
  fs.mkdirSync(place(x), { recursive: true });
  for (const [i, y] of parts.entries()) {
    const done = y.stage === 'ready', old = y.job ? y.marks : [{ from: y.from, to: y.to, words: y.words, liked: y.liked, notes: y.notes, clip: fs.existsSync(place(y, 'wish.jpg')) }];
    for (const m of old) marks.push({ ...m, n: marks.length + 1, done: done || undefined, pic: y.job ? undefined : i + 1, take: undefined });
    for (const [a, b] of [['m', 'before'], ['w', 'wish']]) if (fs.existsSync(place(y, b + '.jpg'))) fs.copyFileSync(place(y, b + '.jpg'), place(x, `${a}${i + 1}.jpg`));
  }
  if (note) marks.push({ n: marks.length + 1, from: marks[0]?.from || 0, to: marks[0]?.to || 1, words: note, late: true });
  x.from = marks[0].from; x.to = Math.min(marks[0].to, x.from + 12); x.marks = marks; x.parts = parts;
  list = [x, ...list.filter((y) => !parts.includes(y))]; for (const y of parts) { cloud.leave(place(y, 'code')).catch(() => {}); fs.rmSync(place(y), { recursive: true, force: true }); }
  say(x, 'you', listing(x)); await pause(false); return { id, count: marks.length };
}
const listing = (x, L = x.marks) => L.map((m) => `${m.n}. ${m.late ? 'the whole episode' : `${m.from.toFixed(2)}-${m.to.toFixed(2)} s`}: ${m.words}${m.liked ? ' / About the clip they chose: ' + m.liked : ''}${m.notes?.length ? ' / Later: ' + m.notes.join(' / ') : ''}${m.done ? ' [built before, on its own]' : ''}`).join('\n');

// ---- the film's memory: who looks how, how things move, how the code of an episode is laid out. It goes along to every job, and every finished job adds to it.
const memF = () => path.join(DIR, 'memory.json');
const ownMemory = () => { try { const m = JSON.parse(fs.readFileSync(memF(), 'utf8')); return { looks: m.looks || [], maps: m.maps || {} }; } catch { return { looks: [], maps: {} }; } };
async function memory() { const a = ownMemory(), b = await cloud.memory().catch(() => null) || {}, had = new Set(a.looks.map((l) => l.who)); return { ...a, looks: [...a.looks, ...(b.looks || []).filter((l) => !had.has(l.who))], moves: b.moves || [] }; }
const remembered = (x, m, all) => { const L = all ? m.looks.filter((l) => l.chapter !== x.chapter) : x.wear?.length ? m.looks.filter((l) => x.wear.includes(l.who)) : []; return `THE FILM'S MEMORY (one film: what is true in one episode is true in all)
${L.length ? 'How they look. Whoever is in this episode wears exactly this look, also where nobody marked it:\n' + L.map((l) => `- ${l.who} (from ${l.name || l.chapter}): ${l.what}${all ? '' : ` Its code lies ready in src/lookdev: ${Object.keys(l.files).join(', ')}. ${l.how}`}`).join('\n') + '\n' : ''}How they move:\n${bullets(m.moves)}${lessons().length ? '\nLearnt from earlier jobs:\n' + bullets(lessons()) : ''}`; };
/** The code of a remembered look is laid into this episode's own folder, as it is. */
async function lay(x, w, m) { x.laid = []; for (const l of m.looks.filter((y) => (x.wear || []).includes(y.who))) for (const [n, text] of Object.entries(l.files)) { if (!/^\w+\.py$/.test(n)) continue; const f = path.join(w, 'src/lookdev', n); if (!fs.existsSync(f)) fs.writeFileSync(f, text); x.laid.push(n); } }

// ---- the road
/** Lists of an older Studio: what was built stays, what was half way is a noted correction again and waits for the one job. */
function modern(L) {
  for (const y of L) {
    if (y.job || ['understand', 'choose', 'noted', 'ready', 'final', 'kept'].includes(y.stage) || (y.stage === 'around' && !y.understood)) continue;
    if (y.stage === 'stopped' && ['final', 'understand', 'choose'].includes(y.back)) { if (y.back === 'final') y.stage = 'ready'; continue; } fresh(y);
  }
  return L;
}
function fresh(y) { Object.assign(y, { stage: 'noted', since: Date.now(), looks: 0, judges: 0, verdicts: [], session: null, base: null, built: 0, pct: 0 }); for (const k of ['next', 'back', 'why', 'retryAt', 'plan', 'todo', 'error', 'sha', 'version', 'began', 'machines', 'passed', 'open', 'unjoined', 'inLine', 'queued', 'whole', 'auto', 'autoAt', 'stood']) delete y[k]; }
// ---- moving house: the fixes go on in the person's other Studio (a server that is always on), and only in one of the two at a time.
// They travel over GitHub, locked with a code that only the person sees: the repository may be public.
let away = null;
const AWAY = () => path.join(DIR, 'away.json'), ABC = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789', keyOf = (code, salt) => crypto.scryptSync(code, salt, 32);
const mine = (f) => (...a) => { if (away) throw new Error((away.night ? 'Your fixes go on at GitHub now: use the page there.' : 'Your fixes go on in your other Studio now.') + ' To work here again, press “Carry on here instead” first.'); return f(...a); };
async function moveOut() {
  if (away) return { code: away.code };
  if (!list.length) throw new Error('There is no fix to move yet.');
  away = { code: '' };                                                                  // from here nothing new starts
  try {
    await hush();
    const files = {}; let size = 0; for (const [n, b] of Object.entries(papers())) { if ((size += b.length) > 60e6) throw new Error('The pictures of your fixes are too big to move.'); files[n] = b.toString('base64'); }
    const M = settings().models || {}, L = path.join(DIR, 'lessons.json');
    const text = JSON.stringify({ v: 1, repo: settings().repo, list, paused, memory: ownMemory(), files, lessons: fs.existsSync(L) ? fs.readFileSync(L, 'utf8') : '', writer: M.geminiFix || '', effort: settings().geminiFixEffort || '' });
    const raw = Array.from({ length: 16 }, () => ABC[crypto.randomInt(ABC.length)]).join(''), salt = crypto.randomBytes(16), iv = crypto.randomBytes(12), c = crypto.createCipheriv('aes-256-gcm', keyOf(raw, salt), iv);
    const body = Buffer.concat([c.update(require('zlib').gzipSync(text)), c.final()]);
    await cloud.park(Buffer.concat([salt, iv, c.getAuthTag(), body]));
    away = { code: raw.match(/.{4}/g).join('-'), at: Date.now() }; fs.writeFileSync(AWAY(), JSON.stringify(away), { mode: 0o600 }); save(); return { code: away.code };
  } catch (e) { away = null; save(); tick(); throw e; }
}
async function moveIn(code) {
  const raw = String(code || '').toUpperCase().replace(/[^A-Z0-9]/g, ''); if (raw.length !== 16) throw new Error('The code has 16 letters and numbers.');
  const b = await cloud.parked(); let p;
  try { const d = crypto.createDecipheriv('aes-256-gcm', keyOf(raw, b.subarray(0, 16)), b.subarray(16, 28)); d.setAuthTag(b.subarray(28, 44)); p = JSON.parse(require('zlib').gunzipSync(Buffer.concat([d.update(b.subarray(44)), d.final()]))); } catch { throw new Error('That code does not open it. Look at it once more in the other Studio.'); }
  await unpack(p); await cloud.unpark().catch(() => {});
  return { count: p.list.length, writer: p.writer, effort: p.effort };
}
/** Whoever is at work stops, and its fix goes back to the step it was in. */
async function hush() { const x = talking; if (!x) return; x.halt = 'rest'; cli.kill(x.child); for (let i = 0; talking && i < 60; i++) await new Promise((r) => setTimeout(r, 500)); if (talking !== x) x.halt = false; }
/** The pictures and notes of all fixes: {'<fix>/<file>': bytes}. */
function papers() { const o = {}; for (const y of list) for (const n of fs.existsSync(place(y)) ? fs.readdirSync(place(y)) : []) if (PAPER.test(n)) o[`${y.id}/${n}`] = fs.readFileSync(place(y, n)); return o; }
const PAPER = /^[\w-]+\.(jpg|patch|json|md|txt)$/;
const goods = () => ({ list, paused, memory: ownMemory(), lessons: fs.existsSync(lessonsF()) ? fs.readFileSync(lessonsF(), 'utf8') : '' });
/** What another Studio packed: {list, files (base64), lessons}. */
async function unpack(p) {
  if (talking && p.list.some((y) => y.id === talking.id)) throw new Error('One of these fixes is being worked on here already.');
  for (const y of p.list) if (!/^[a-z0-9-]+$/.test(y.id)) throw new Error('This parcel is broken.');
  for (const [n, t] of Object.entries(p.files)) { const [id, f] = n.split('/'); if (!p.list.some((y) => y.id === id) || !PAPER.test(f || '')) continue; fs.mkdirSync(path.join(DIR, id), { recursive: true }); fs.writeFileSync(path.join(DIR, id, f), Buffer.from(t, 'base64')); }
  if (p.lessons) fs.writeFileSync(path.join(DIR, 'lessons.json'), p.lessons);
  const got = new Set(p.list.map((y) => y.id)); for (const y of p.list) await cloud.leave(place(y, 'code')).catch(() => {});
  if (p.memory) fs.writeFileSync(memF(), JSON.stringify(p.memory));
  paused = p.paused !== false; fs.writeFileSync(PAUSE(), JSON.stringify({ paused }));
  list = modern(p.all ? p.list : [...p.list, ...list.filter((y) => !got.has(y.id))]); resting = true;
  for (const y of p.list) { delete y.checking; y.session = null; fs.mkdirSync(place(y), { recursive: true }); }          // (the code comes back by itself when a step needs it: here())
  away = null; fs.rmSync(AWAY(), { force: true }); adopted = false; resting = false; save(); setTimeout(tick, 50);
}
/** Handed over to GitHub (night.js), and back. */
async function lend(send) { if (away) throw new Error('Your fixes are somewhere else already.'); away = { night: true, code: '' }; try { await hush(); await send(goods(), papers()); away = { night: true, at: Date.now() }; fs.writeFileSync(AWAY(), JSON.stringify(away), { mode: 0o600 }); save(); } catch (e) { away = null; save(); setTimeout(tick, 50); throw e; } }
let resting = false;
function stayHere() { away = null; fs.rmSync(AWAY(), { force: true }); cloud.unpark().catch(() => {}); save(); setTimeout(tick, 50); }
/** A fix that was repaired by hand in the repository (dualforge/film/repairs.json) takes the place of the one here; what was built upon the old one is built again. */
async function adopt() {
  for (const p of list.length ? await cloud.repairs() : []) {
    const x = list.find((y) => y.id === p.id); if (!x || x.repair === p.version || ['understand', 'choose', 'final', 'kept'].includes(x.stage) || x.at > Date.parse(p.date)) continue;
    const w = place(x, 'code'), it = { ...x, ...p, id: x.id }; await cloud.workspace(w, p.base, p.branch, PARTS(it)); await cli.hide(w);
    fs.writeFileSync(place(x, 'repair.patch'), p.patch); await git(w, 'apply', '--cached', '--whitespace=nowarn', place(x, 'repair.patch')); await git(w, 'checkout', '--', `src/lookdev/${x.look}`);
    if ((await check(it, w)).length) throw new Error('The repair does not fit.');
    await push(it, w, 'repaired by Claude'); const { c } = await chapter(x.chapter);
    const late = list.filter((y) => y !== x && (y.over || []).includes(x.id) && !['final', 'kept'].includes(y.stage));
    Object.assign(x, { marked: x.marked || [x.from, x.to], from: p.from, to: p.to, sha: it.sha, base: p.base, from0: c.sha0, over: [], video: p.video, at0: p.at, version: p.version, result: p.result, repair: p.version, stage: 'ready', built: Date.now(), since: Date.now(), passed: true, open: [], todo: null, summary: p.summary, verdicts: [...(x.verdicts || []), { verdict: 'pass', mark: p.mark, problems: [] }] });
    for (const k of ['why', 'back', 'retryAt', 'next', 'inLine', 'machines', 'unjoined', 'began']) delete x[k]; say(x, 'claude', p.summary);
    for (const y of late) { fresh(y); say(y, 'machine', `The fix before this one (${clock(x.from)}) was repaired, so this one is built again upon it.`); }
  }
}
let adopted = false;
async function tick() {
  if (!DIR || adopted === null || away || resting || paused) return;
  if (!adopted && !talking && list.length) { adopted = null; try { await Promise.race([adopt(), new Promise((_, n) => setTimeout(() => n(new Error('slow')), 60000).unref())]); } catch { /* no network: at the next start */ } adopted = true; }
  for (const x of list.filter((y) => CLOUD.includes(y.stage) && !y.checking)) { x.checking = true; Object.defineProperty(x, 'checking', { enumerable: false }); wait(x).catch((e) => { x.trouble = e.message; }).finally(() => { x.checking = false; }); }
  if (talking) return;
  const x = list.filter((y) => AT_WORK.includes(y.stage) && !(y.retryAt > Date.now())).sort((a, b) => a.since - b.since || a.at - b.at)[0];
  if (!x) return;
  talking = x; const was = x.stage; let went = 'ok';
  try { await STEP[was](x); } catch (e) {
    went = `${e.who || 'the step'}: ${e.kind || 'failed'}`;
    if (x.halt === 'rest') x.halt = false;                                                       // (stopped for everybody, or the machine changes: it goes on right here later)
    else if (x.halt || e.kind === 'stop') { Object.assign(x, { halt: false, back: was, stage: 'stopped', why: 'You stopped it.' }); }
    else if (e.kind === 'cap') { if (x.sha && x.version) { say(x, 'machine', 'Claude\'s share for this job is used. It stays as it is now; what is open is written down.'); to(x, 'ready'); } else Object.assign(x, { back: was, stage: 'stopped', why: e.message }); }
    else if (e.kind === 'limit') { x.retryAt = Date.now() + 30 * 60000; x.why = e.who === 'gemini' ? `Gemini has nothing left for now${process.env.DUALFORGE_NIGHT ? ' (at GitHub it only has Google\'s small free share; on your computer it works with your own plan)' : ''}. It waits and costs no Claude. I try again by myself every half hour.` : 'Claude\'s plan has nothing left for now. I try again by myself every half hour.'; }
    else if (!['login', 'missing'].includes(e.kind) && (x.tries || 0) < AGAIN.length) { const m = AGAIN[x.tries || 0]; x.tries = (x.tries || 0) + 1; x.retryAt = Date.now() + m * 60000; x.why = `That did not work. I try again by myself ${m < 1 ? 'in a moment' : `in ${m} minutes`} (${x.tries} of ${AGAIN.length}); you don't have to do anything.\n` + e.message.slice(0, 500); }
    else Object.assign(x, { tries: 0, back: was, stage: 'stopped', why: e.kind === 'login' || e.kind === 'missing' ? 'One of the two is not signed in or not installed. See “Settings & check”, then press Carry on.\n' + e.message.slice(0, 400) : e.message.slice(0, 1200) });
    if (list.includes(x)) save();
  }
  bus.emit('step', `${x.id} ${was}: ${went}, now ${x.stage}${x.retryAt > Date.now() ? ', again in ' + Math.ceil((x.retryAt - Date.now()) / 60000) + ' min' : ''}`);
  if (x.stage !== was) x.tries = 0;
  delete x.child; talking = null; setTimeout(tick, 50);
}
/** Every time a new, short message: Claude is never given an old conversation again, and one job may not cost more than a few. */
async function ask(x, who, prompt, o = {}) {
  const S = settings(), M = S.models || {}, g = who === 'gemini', W = /gemini/i.test(M.geminiFix || '') ? M.geminiFix : '';
  if (!g && (x.spent || 0) >= CLAUDE) throw Object.assign(new Error('Claude\'s share for this job is used.'), { kind: 'cap', who });
  if (!g) x.spent = (x.spent || 0) + 1;
  const r = await run({ who, prompt, cwd: o.cwd || place(x), mode: o.mode || 'read', lean: true, session: g ? o.session : undefined, keep: g && o.keep, minutes: Math.max(30, S.minutes || 30), settings: S, model: g ? (o.light ? M.geminiRead : W || M.geminiBuild) : M.claudeBig || M.claudeLight, effort: g ? (o.light || /-(low|medium|high|xhigh|max|extra)$/.test(W) ? '' : W ? S.geminiFixEffort || S.geminiEffort : S.geminiEffort) : S.claudeEffort || 'medium',
    hold: (c) => { Object.defineProperty(x, 'child', { value: c, enumerable: false, configurable: true, writable: true }); }, onLog: (t) => { Object.defineProperty(x, 'doing', { value: String(t).slice(0, 90), enumerable: false, configurable: true, writable: true }); bus.emit('fix'); } }).catch((e) => { e.who = who; if (!g && ['limit', 'login', 'missing'].includes(e.kind)) x.spent--; throw e; });
  const u = (x.use ??= { gemini: { calls: 0, tokens: 0 }, claude: { calls: 0, tokens: 0 } })[who]; u.calls++; u.tokens += (r.usage?.read || 0) + (r.usage?.wrote || 0);
  if (x.halt) throw Object.assign(new Error('You stopped it.'), { kind: 'stop' });
  return r;
}
async function askJson(x, who, prompt, good, o = {}) {
  let r;
  for (let k = 0; k < 2; k++) {
    r = await ask(x, who, k ? prompt + '\n\nYour last answer was not in the agreed form. Answer with the JSON object only, nothing round it, and write no file.' : prompt, k && who === 'gemini' ? { ...o, mode: 'edit' } : o);
    const j = cli.json(r.text);
    if (j && good(j)) return j;
  }
  throw new Error(`${who === 'claude' ? 'Claude' : 'Gemini'} did not answer in the agreed form. It said: ${r.text.slice(0, 300)}`);
}
const lessonsF = () => path.join(DIR, 'lessons.json');
const lessons = () => { try { return JSON.parse(fs.readFileSync(lessonsF(), 'utf8')); } catch { return []; } };
async function facts(x) {
  const { film: f } = await chapter(x.chapter), tl = await cloud.timeline(x.video);
  return { cast: bullets(f.cast), rules: bullets(f.rules), story: around(tl, 0, x.whole?.end || 600), text: `${x.name} of an animated movie (Minecraft meets Roblox, made in Blender). The moment is ${x.from.toFixed(2)} s to ${x.to.toFixed(2)} s of the chapter.\n\nTHE STORY (every line of the chapter, and the beats round the moment):\n${around(tl, x.from, x.to)}\n\nTHE PERSON SAYS IS WRONG, in their own words:\n${x.words}${x.wish ? '\nAnd then, about the AI version: ' + x.wish : ''}` };
}
const seen = (x) => `before.jpg is the moment as it is now, six pictures in order with their seconds${x.circled ? '; the person drew a red ring round the wrong part' : ''}.`;

const round_ = (x) => fs.existsSync(place(x, 'around.jpg')) ? `${fs.existsSync(place(x, 'scene.jpg')) ? ' scene.jpg is the whole scene it belongs to, two pictures of every shot: understand from it what happens, who is where, where they come from and what they do next.' : ''} around.jpg is the film round the moment, in order with the seconds; the pictures in a red frame are the ones the person marked.${x.cuts?.length ? ` The shot changes at ${x.cuts.map((t) => t.toFixed(2)).join(', ')} s.` : ''}` : '';
const STEP = {
  // Gemini looks at the moment and says back, in plain words, what is meant
  async understand(x) {
    const f = await facts(x);
    const j = await askJson(x, 'gemini', `Open the picture before.jpg in this folder${round_(x) ? ', then around.jpg and scene.jpg,' : ''} and look at ${round_(x) ? 'them' : 'it'} well. ${seen(x)}${round_(x)}

${f.text}

THE CAST:
${f.cast}

HOW THIS FILM IS MADE:
${f.rules}

Work out what the person means. They are not a technician; take their words seriously and look for what they point at in the pictures, and see it in the whole scene: what came before, what comes after, where the same thing goes wrong again. Then imagine the best version of this moment, as a great film director would shoot it.
Answer with one JSON object and nothing else, and write no file:
{"understood": "one or two plain sentences to the person: what is wrong there and what they want instead",
 "keep": ["what is good there now and must stay"],
 "shot": "the better version for a video generator, 60 to 110 words: who (describe each one fully, as in the cast, never by name only), where, the ONE thing that happens, how the body moves, then what the camera does, then the light. Plain sentences. No list of forbidden things."}`, (y) => y.understood && y.shot);
    x.understood = String(j.understood); x.keep = [].concat(j.keep || []).map(String); say(x, 'gemini', x.understood);
    x.prompt = `Cinematic 3D animated film, one continuous 8-second shot. ${String(j.shot).trim()} Real weight and momentum, motion blur, volumetric light, deep parallax, high-end animated feature quality. No music, no dialogue, no text.`;
    delete x.wish;
    if (x.ai) shoot(x, false);
    to(x, x.ai ? 'choose' : 'noted');
  },
  // Gemini, the heavy work: it reads the code of the episode, all corrections at once, and what the film remembers
  async scout(x) {
    const w = await here(x), f = await facts(x), m = await memory(), old = m.maps[x.chapter]; pictures(x, w);
    const P = x.marks.filter((y) => y.pic);
    const j = await askJson(x, 'gemini', `You are the builder of a two-person team. ${x.name} of an animated movie (Minecraft meets Roblox, made in Blender) gets all its corrections in ONE job. First understand all of them together, and the code. Change nothing yet.

ALL THE CORRECTIONS, in the person's own words:
${listing(x)}
The pictures of them are in .dualforge: ${P.slice(0, 40).map((y) => `number ${y.n}: m${y.pic}.jpg${y.clip ? ` and w${y.pic}.jpg (an AI clip they chose: an idea only, never to be copied)` : ''}`).join('; ') || 'none'}. Look at them.

THE STORY (beats and every spoken line, with their seconds):
${f.story}

THE CAST:
${f.cast}

${remembered(x, m, true)}

The Blender code of this episode is src/lookdev/${x.look}; it uses the other files in src/lookdev.${old ? `\nWHAT YOU WROTE DOWN ABOUT THIS CODE LAST TIME (check it, lines may have moved):\n${old.how}\n${bullets(old.tools)}\n${bullets(old.traps)}` : ''}

Many of the corrections belong together: the same run, the same character, the same camera fault, the same scene. Find what they have in common, so that one change in one place solves several. Say where two of them pull in different directions. “built before, on its own” means: somebody built it without knowing the others; it must still be true in the end, and may be built better.
Answer with one JSON object and nothing else, and write no file:
{"marks": [{"n": number, "want": "what they want there, in one or two exact sentences, with the cause you found in the code"}],
 "together": ["which numbers belong together and the one thing that solves them, or where they clash"],
 "looks": ["the names out of the film's memory of everybody who is seen in this episode"],
 "how": "how the code is laid out: the functions of each shot, the shared ones, where the poses, cameras and looks are made; real names and line numbers, under 500 words",
 "tools": ["helpers that are already there: name, file, what it does"],
 "traps": ["what breaks easily here"]}`, (y) => Array.isArray(y.marks) && y.how, { cwd: w, session: x.session, keep: true });
    await clean(w);
    for (const y of x.marks) y.want = String(j.marks.find((z) => Number(z.n) === y.n)?.want || '').slice(0, 700);
    const names = m.looks.filter((l) => l.chapter !== x.chapter).map((l) => l.who), said = [].concat(j.looks || []).map((t) => String(t).toLowerCase());
    x.wear = names.filter((n) => said.some((t) => t.includes(n.replace(/^the /, '').toLowerCase())));
    x.map = { how: String(j.how).slice(0, 6000), tools: [].concat(j.tools || []).slice(0, 20), traps: [].concat(j.traps || []).slice(0, 12) }; x.together = [].concat(j.together || []).map(String).slice(0, 12);
    say(x, 'gemini', `I read all ${x.marks.length} corrections together.\n${bullets(x.together)}${x.wear.length ? `\nFrom the film's memory: ${x.wear.join(', ')}, the same as in the other episodes.` : ''}`);
    if (x.shown === (x.at0 || x.video) && fs.existsSync(place(x, 'scene.jpg'))) return to(x, 'plan');
    await order(x, 'around'); to(x, 'around');
  },
  // Claude, one short new message: what to do with each of them, and when it is right
  async plan(x) {
    const m = await memory(), f = await facts(x), have = (n) => fs.existsSync(place(x, n));
    const j = await askJson(x, 'claude', `You direct ${x.name} of an animated movie (Minecraft meets Roblox, Blender). Your partner writes all the code and knows it; you decide. All corrections are built in one go.${have('around.jpg') ? ' Open around.jpg (the marked moments, with their seconds) once' + (have('scene.jpg') ? ', and scene.jpg (the episode, two pictures of every shot) only if you need it' : '') + '.' : ''}

THE CORRECTIONS (the person's words; then what your partner found):
${x.marks.map((y) => listing(x, [y]) + (y.want ? `\n   -> ${y.want}` : '')).join('\n')}

WHAT BELONGS TOGETHER:
${bullets(x.together)}

THE STORY:
${f.story}

${remembered(x, m, true)}

THE RULES OF THIS FILM:
${f.rules}

For each number: what exactly happens instead (body, weight, timing, camera), only as much as the person's complaint needs. One film: the same character moves and looks the same way everywhere. The sound and the length stay.
Answer with one JSON object and nothing else, under 900 words:
{"first": "what is changed once for several numbers, and which", "marks": [{"n": number, "do": "under 45 words", "see": "what must be seen in the picture, under 15 words"}]}`, (y) => Array.isArray(y.marks) && y.marks.length);
    x.plan = { first: String(j.first || ''), marks: j.marks.map((y) => ({ n: Number(y.n), do: String(y.do || ''), see: String(y.see || '') })) };
    say(x, 'claude', `The plan for all of them:\n${x.plan.first}\n${x.plan.marks.map((y) => `${y.n}. ${y.do}`).join('\n')}`); to(x, 'build');
  },
  // Gemini writes all of it, in as many goes as it needs; its own conversation is its memory
  async build(x) {
    const w = await here(x), m = await memory(), f = await facts(x), again = x.sha && x.sha !== x.base; pictures(x, w); await lay(x, w, m);
    const intro = `You are the animator and builder of a two-person team. ${x.name} of an animated movie (Minecraft meets Roblox, made in Blender) gets all its corrections in ONE job. ${again ? 'A part of it is built already in the files of this folder: read it first.' : 'Write the Blender code now, in the files of this folder. Don\'t propose: do it.'}

ALL THE CORRECTIONS (the person's words), and how the director wants each solved:
${x.plan.first}
${x.marks.map((y) => { const p = x.plan.marks.find((z) => z.n === y.n); return listing(x, [y]) + (p ? `\n   DO: ${p.do}\n   MUST BE SEEN: ${p.see}` : ''); }).join('\n')}

${remembered(x, m)}

THE STORY:
${f.story}

THE RULES OF THIS FILM:
${f.rules}

HOW THE CODE IS LAID OUT:
${x.map.how}
${bullets(x.map.tools)}
${bullets(x.map.traps)}

- Change only src/lookdev/${x.look}, and put what is new in src/lookdev/${OWN(x)}, which it imports. No other file. (The remembered looks lie ready as their own files: use them, don't copy or change them.)
- Solve what belongs together once, in one place, and use it in every shot that needs it. If earlier corrections left several files that do the same thing, leave only the best one in use.
- Everything the person did not complain about stays as it is: story, sound, length, the other shots. The whole episode is drawn and compared with the film.
- Any frame can be asked for alone, on another machine, in any order: a frame depends only on its time. No random numbers without a fixed seed. The command line stays as it is.
- Real timing: wind-up, action, overshoot, settle; bodies lean, heads follow the eyes, feet stay on the ground, hands touch what they hold.
- Nothing from the internet, no other programs. You can't render here: you get pictures back.`;
    const left = x.marks.filter((y) => !(x.did || []).includes(y.n)).map((y) => y.n), ends = '\nWork through them one after the other. If it gets too much for one go, finish some of them properly and stop there: you are asked again for the rest. End your answer with two sentences on what you built and this last line, with the numbers that are completely built now:\nDONE: 1, 2, 3';
    const r = await ask(x, 'gemini', `${x.session ? '' : intro + '\n\n'}${x.error ? 'Your code stopped with this error on the render machine. Find the cause and repair it:\n' + x.error.slice(-3500) : x.todo ? `Correct this in the code now${x.todoBy === 'claude' ? ' (the director looked at the moving pictures)' : x.todoBy === 'you' ? ' (the person watched it)' : ''}:\n${x.todo.map((y) => `- ${y.n ? 'Number ' + y.n + ': ' : ''}${y.what}${y.fix ? ' -> ' + y.fix : ''}`).join('\n')}\nDon't answer a point by hiding it: solve it.` : `Still to be built: ${left.join(', ')}.`}${ends}`, { cwd: w, mode: 'edit', session: x.session, keep: true });
    x.session = r.session || x.session || null;
    for (const n of (/DONE:\s*([\d ,]+)/i.exec(r.text)?.[1] || '').match(/\d+/g) || []) if (!x.did.includes(+n)) x.did.push(+n);
    const bad = await check(x, w);
    if (bad.length) {
      if (bad.nothing && (x.empty = (x.empty || 0) + 1) > 2) { x.empty = 0; if (x.sha && x.sha !== x.base) { x.todo = null; delete x.error; x.did = x.marks.map((y) => y.n); } else throw new Error('Gemini did not change the code. It said: ' + r.text.slice(0, 400)); }
      else { if (!bad.nothing && (x.broken = (x.broken || 0) + 1) > 4) { x.broken = 0; throw new Error('The code still does not hold after four tries:\n' + bullets(bad)); } x.todo = bad.map((what) => ({ what })); delete x.error; delete x.todoBy; save(); return; }
    } else { x.empty = x.broken = 0; x.todo = null; delete x.error; delete x.todoBy; say(x, 'gemini', r.text); await push(x, w, 'built by Gemini'); }
    x.passes = (x.passes || 0) + 1;
    if (x.marks.some((y) => !x.did.includes(y.n)) && x.passes < PASSES) return save();                // the rest of them, in the same conversation
    const next = x.judges || x.looks >= LOOKS || x.unjoined ? 'motion' : 'stills'; await order(x, next); to(x, next);
  },
  // Gemini looks at what its own code drew: this costs Claude nothing
  async look(x) {
    const w = await here(x); pictures(x, w); x.looks++;
    const j = await askJson(x, 'gemini', `Your code was rendered. Open .dualforge/now.jpg: pictures of the corrections, with their seconds. Next to it: .dualforge/around.jpg, the same moments before.
What must be seen:
${x.plan.marks.map((y) => { const k = x.marks.find((z) => z.n === y.n); return k ? `${y.n}. (${k.from.toFixed(1)}-${k.to.toFixed(1)} s) ${y.see}` : ''; }).filter(Boolean).join('\n')}
Be a hard judge of your own work, number by number. Look for: nothing changed, bodies through things or through each other, floating feet, hands that don't touch, dead faces, someone out of the picture, stiff poses, a dull camera, a character that looks different from one picture to the next.
Answer with one JSON object and nothing else, and write no file: {"open": [{"n": number, "what": "what is wrong", "fix": "what you will change"}]} (an empty list when all of it holds)`, (y) => Array.isArray(y.open), { cwd: w, session: x.session, keep: true });
    await clean(w);
    if (!j.open.length || x.looks >= LOOKS) { say(x, 'gemini', j.open.length ? 'Now the moving episode. What I still see:\n' + bullets(j.open) : 'I looked at my pictures: they hold. Now the moving episode.'); await order(x, 'motion'); return to(x, 'motion'); }
    say(x, 'gemini', 'I looked at my own pictures and correct:\n' + bullets(j.open)); x.todo = j.open; to(x, 'build');
  },
  // Claude, one short new message: number by number
  async judge(x) {
    const again = x.verdicts?.at(-1)?.problems; x.judges++;
    let j; try { j = await askJson(x, 'claude', `You direct an animated movie (Minecraft meets Roblox, Blender). Your partner built these corrections of ${x.name}. Open now.jpg once: the new pictures, with their seconds${fs.existsSync(place(x, 'around.jpg')) ? '; open around.jpg (the same moments before) only if you need it' : ''}.

${x.marks.map((y) => { const p = x.plan.marks.find((z) => z.n === y.n); return `${listing(x, [y])}${p ? `\n   Must be seen: ${p.see}` : ''}`; }).join('\n')}${again?.length ? '\n\nYou sent these back last time, look at them first:\n' + bullets(again.map((y) => `${y.n}. ${y.what}`)) : ''}

The person rejected earlier work because nobody marked it honestly. Name only what you can see and what the person would send back. One character must look the same in every picture.
Answer with one JSON object and nothing else, under 400 words:
{"mark": 1 to 10, "open": [{"n": number, "what": "what is wrong", "fix": "exactly what to do"}], "summary": "to the person, two plain sentences", "lesson": "one general rule, only if your partner would repeat a mistake, else empty"}`, (y) => Array.isArray(y.open)); } catch (e) { x.judges--; throw e; }
    x.verdicts = [...(x.verdicts || []), { verdict: j.open.length ? 'fix' : 'pass', mark: Number(j.mark) || 0, problems: j.open }]; x.summary = String(j.summary || ''); x.open = j.open; x.passed = !j.open.length;
    if (j.lesson) fs.writeFileSync(lessonsF(), JSON.stringify([...lessons().filter((l) => l !== j.lesson), String(j.lesson).slice(0, 300)].slice(-20)));
    say(x, 'claude', `${Number(j.mark) || '?'} out of 10.${j.open.length ? '\nStill open:\n' + bullets(j.open.map((y) => ({ what: `${y.n}. ${y.what}`, fix: y.fix }))) : ' All of them pass.'}`);
    if (x.passed || x.judges >= JUDGES) return to(x, 'learn');
    x.todo = x.open; x.todoBy = 'claude'; to(x, 'build');
  },
  // what this job taught goes into the film's memory, so that no episode starts from nothing
  async learn(x) {
    try {
      const w = await here(x), j = await askJson(x, 'gemini', `The corrections of ${x.name} are built. Write down for yourself what the next job has to know; it starts without this conversation. Read the code again where you need to.
Answer with one JSON object and nothing else, and write no file:
{"how": "how src/lookdev/${x.look} is laid out now: the functions of each shot, the shared ones; real names and line numbers, under 500 words", "tools": ["helpers: name, file, what it does"], "traps": ["what breaks easily"],
 "looks": [{"who": "two or three words, like: the dragon", "what": "how it looks, so exact that anybody would know it", "how": "the calls another episode needs to give it this look, in order, and the per-frame calls", "files": ["every .py file of src/lookdev this look needs, with what those files import, without the episode's own file and the film's shared ones"]}]}
In looks only a character or creature whose look was made new in this episode (not one that came out of the film's memory).`, (y) => y.how && Array.isArray(y.looks), { cwd: w, session: x.session, keep: true });
      await clean(w); const m = ownMemory(); m.maps[x.chapter] = { how: String(j.how).slice(0, 6000), tools: [].concat(j.tools || []).slice(0, 20), traps: [].concat(j.traps || []).slice(0, 12) };
      for (const l of j.looks.slice(0, 4)) {
        const files = {}; for (const n of [].concat(l.files || []).map((n) => path.basename(String(n))).slice(0, 6)) { const p = path.join(w, 'src/lookdev', n); if (/^\w+\.py$/.test(n) && n !== x.look && fs.existsSync(p) && fs.statSync(p).size < 120000) files[n] = fs.readFileSync(p, 'utf8'); }
        const who = String(l.who || '').slice(0, 40); if (who && Object.keys(files).length && !(x.wear || []).includes(who)) m.looks = [{ who, what: String(l.what).slice(0, 900), how: String(l.how).slice(0, 1200), chapter: x.chapter, name: x.name, files }, ...m.looks.filter((y) => y.who !== who)];
      }
      fs.writeFileSync(memF(), JSON.stringify(m)); say(x, 'gemini', 'I wrote down what the next episodes have to know.');
    } catch (e) { if (x.halt || e.kind === 'stop') throw e; }                                     // (only a note: the episode is ready all the same)
    to(x, 'ready');
  }
};
const OWN = (x) => `fix_${x.id.replace(/-/g, '_')}.py`;
const PARTS = (x) => ['/src/', '/tools/', '/story/', '/CLAUDE.md', `/${x.prep}/timeline.json`];
/** At which seconds the corrections are looked at: the middle of each, and its end while there is room; and the rest of the episode, when something holds for all of it. */
const times = (x, most = 24) => { const end = x.whole.end - 0.05, T = x.marks.filter((m) => !m.late), two = T.length * 2 <= most, P = T.flatMap((m) => two ? [m.from + (m.to - m.from) * 0.4, m.from + (m.to - m.from) * 0.85] : [(m.from + m.to) / 2]); const all = P.length + 6 <= most && (!P.length || x.wear?.length || x.marks.some((m) => m.late)), L = [...new Set([...P, ...(all ? [0.1, 0.25, 0.4, 0.55, 0.7, 0.85].map((k) => k * end) : [])].map((t) => Math.round(Math.min(end, t) * 24) / 24))].sort((a, b) => a - b); return L.length > most ? Array.from({ length: most }, (_, i) => L[Math.floor(i * L.length / most)]) : L; };
/** The episode's code in its folder, as far as it is built. */
async function here(x) { const w = place(x, 'code'); if (fs.existsSync(path.join(w, '.git'))) return w; const built = x.sha && x.sha !== x.base; x.session = null; await cloud.workspace(w, built ? x.sha : x.base, built ? 'fix/' + x.id : x.branch, PARTS(x)); await cli.hide(w); return w; }
function pictures(x, w) { const d = path.join(w, '.dualforge'); fs.mkdirSync(d, { recursive: true }); for (const n of ['around.jpg', 'scene.jpg', 'now.jpg', ...(x.marks || []).filter((m) => m.pic).flatMap((m) => [`m${m.pic}.jpg`, `w${m.pic}.jpg`])]) if (fs.existsSync(place(x, n))) fs.copyFileSync(place(x, n), path.join(d, n)); }
const git = async (w, ...a) => { const r = await cli.execP('git', [...(cli.WIN ? ['-c', 'core.longpaths=true'] : []), '-C', w, ...a], { timeout: 180000, env: { ...process.env, GIT_TERMINAL_PROMPT: '0' } }); if (r.code) throw new Error('git: ' + (r.err || r.out).replace(/:\/\/[^@/\s]*@/g, '://').trim().slice(-400)); return r.out.trim(); };
async function clean(w) { await git(w, 'reset', '-q', '--hard', 'HEAD'); await git(w, 'clean', '-fdq'); }
/** The machine's own checks: only the two allowed files, and Python must be able to read them. */
async function check(x, w) {
  const mine = [`src/lookdev/${x.look}`, `src/lookdev/${OWN(x)}`, ...(x.laid || []).map((n) => 'src/lookdev/' + n)], bad = [];
  await git(w, 'add', '-A'); let files = (await git(w, 'diff', '--cached', '--name-only', 'HEAD')).split('\n').filter(Boolean);
  for (const p of files.filter((y) => !mine.includes(y))) { await git(w, 'reset', '-q', 'HEAD', '--', p); await git(w, 'checkout', 'HEAD', '--', p).catch(() => fs.rmSync(path.join(w, p), { force: true })); }
  files = files.filter((y) => mine.includes(y));
  if (!files.length) { const b = ['No file has changed. Write the change into the files themselves.']; b.nothing = true; return b; }
  for (const p of files) {
    const f = path.join(w, p); if (!fs.existsSync(f)) { bad.push(p + ' is gone'); continue; }
    if (fs.lstatSync(f).isSymbolicLink()) { bad.push(p + ' is a link; it must be a plain file'); continue; }
    const t = fs.readFileSync(f, 'utf8');
    if (/\b(subprocess|socket|urllib|requests|ctypes|os\.system|os\.popen|eval\(|exec\()/.test(added(t, await git(w, 'show', 'HEAD:' + p).catch(() => '')))) bad.push(p + ': no other programs, no internet, no eval in the film\'s code');
    for (const py of cli.WIN ? ['py', 'python'] : ['python3', 'python']) {
      const r = await cli.execP(py, ['-I', '-c', 'import sys;compile(open(sys.argv[1],encoding="utf-8").read(),sys.argv[2],"exec")', f, p]);
      if (r.code === 'ENOENT' || /not found|was not found/i.test(r.err)) continue;                                 // (no Python here: the render machine will say)
      if (r.code) bad.push(p + ': ' + r.err.trim().split('\n').slice(-3).join(' ').slice(0, 300)); break;
    }
  }
  return bad;
}
const added = (now, old) => { const o = new Set(old.split(/\r?\n/)); return now.split(/\r?\n/).filter((l) => !o.has(l)).join('\n'); };
async function push(x, w, by) {
  await git(w, 'add', '-A');
  const who = (await cli.execP('git', ['-C', w, 'config', 'user.email'])).out.trim() ? [] : ['-c', 'user.name=DualForge Studio', '-c', 'user.email=studio@localhost'];
  await git(w, ...who, 'commit', '-q', '--no-verify', '-m', `${x.name}, ${x.job ? `${x.marks.length} corrections in one job` : `${x.from.toFixed(2)}-${x.to.toFixed(2)} s: ${x.words.split('\n')[0].slice(0, 80)}`}\n\nA fix from DualForge Studio, planned by Claude and Gemini, ${by}.`);
  x.sha = await git(w, 'rev-parse', 'HEAD'); await cloud.pushCode(w, x.sha, 'fix/' + x.id);
}
const seenAt = (x) => x.job ? times(x) : [...(x.plan?.shot || []).map((s) => (Number(s.from) + Number(s.to)) / 2), ...(x.plan?.stills || [])].filter((t) => t >= 0 && t < x.whole.end).slice(0, 60);
async function order(x, kind) {
  let { sha, video, at0 } = x;
  if (kind === 'around') sha = x.base;                                                           // (nothing is built yet)
  if (kind === 'final') {                                                                        // into the episode as it is kept now, with the newest code that holds this fix
    const { c } = await chapter(x.chapter); video = c.video; at0 = c.at;
    const z = list.filter((y) => y.chapter === x.chapter && y !== x && ['final', 'kept'].includes(y.stage) && (y.over || []).includes(x.id) && age(y) > age(x)).sort(newer)[0]; if (z) sha = z.sha;
  }
  x.round++; x.result = 'preview-fix-' + x.id; x.ordered = Date.now(); delete x.trouble; delete x.machines; save();
  await cloud.order(`fix-${x.id}-${x.round}`, { id: x.id, round: x.round, kind, sha, look: x.look, prep: x.prep, video, ...(at0 ? { at: at0 } : {}), ...(x.whole ? { whole: x.whole.end, seen: seenAt(x), ...(kind === 'final' ? { ranges: x.ranges || [] } : {}) } : {}), from: x.from, to: x.to, times: x.job ? times(x) : x.plan?.stills || [], ...(x.job ? { marks: true } : {}) });
}
async function wait(x) {
  if (x.queued) {                                                                                // one at a time goes into an episode, else the second would undo the first
    if (list.some((y) => y !== x && y.chapter === x.chapter && y.stage === 'final' && (!y.queued || y.since < x.since))) return;
    delete x.queued; try { await order(x, 'final'); } catch (e) { x.queued = true; throw e; } return;
  }
  if (x.stage === 'around' && !x.ordered) { if (Date.now() - x.at > 5 * 60000) return to(x, 'understand'); return order(x, 'around'); }
  if (Date.now() - x.ordered < 45000 && every > 5000) return;
  const stage = x.stage, r0 = x.round, r = await cloud.answer(x.result, r0);
  if (!list.includes(x) || !CLOUD.includes(stage)) return;
  if (!r) {
    const name = `fix-${x.id}-${x.round}`, M = await cloud.machines(name); if (M && x.stage === stage && x.round === r0) { x.pct = progress(x); x.machines = M; bus.emit('fix'); }
    if (stage === 'around' && Date.now() - x.ordered > 20 * 60000) return to(x, x.job ? 'plan' : 'understand');
    if (M?.over && (x.over0 = (x.over0 || 0) + 1) > 10 && (x.lost = (x.lost || 0) + 1) < 3) { x.over0 = 0; say(x, 'machine', 'GitHub ended without giving the pictures back. I ask it again.'); return order(x, stage); }   // nobody has to press anything
    if (Date.now() - x.ordered > (x.whole ? 9 : 4) * 3600000) { Object.assign(x, { back: stage, stage: 'stopped', why: 'GitHub gave no answer for hours. “Carry on” asks it again.' }); save(); } return; }
  cloud.done(`fix-${x.id}-${x.round}`).catch(() => {});
  if (stage === 'around') {                                                                      // without them it goes on all the same
    if (r.run.ok && r.sheet?.length) { fs.writeFileSync(place(x, 'around.jpg'), r.sheet); if (r.scene?.length) fs.writeFileSync(place(x, 'scene.jpg'), r.scene); if (!fs.existsSync(place(x, 'before.jpg'))) fs.writeFileSync(place(x, 'before.jpg'), r.sheet); x.cuts = [].concat(r.run.cuts || []).map(Number).filter((t) => t >= 0); x.shown = x.at0 || x.video; x.wide = !!x.whole; }
    return to(x, x.job ? 'plan' : 'understand');
  }
  if (r.sheet?.length) fs.writeFileSync(place(x, 'now.jpg'), r.sheet);
  if (r.run.seam) {                                                                              // the code runs, but the moment does not fit into the film: back to them, never to the person
    x.unjoined = (x.unjoined || 0) + 1; x.todo = [{ what: String(r.run.error).slice(0, 2500) }];
    say(x, 'machine', x.whole ? String(r.run.error) + ' It goes back.' : 'I put it into the film and compared: it does not fit yet, so it goes back.\n' + String(r.run.error).split('\n').slice(1).join('\n'));
    if (x.unjoined > 3) { Object.assign(x, { unjoined: 1, back: 'build', stage: 'stopped', why: 'After three tries it still does not fit into the film. “Carry on” lets them try again.' }); return save(); }
    return to(x, 'build');
  }
  if (!r.run.ok) {
    if (stage === 'final' || r.run.machine) { Object.assign(x, { stage: x.passed !== undefined ? 'ready' : 'stopped', back: 'build', since: Date.now(), why: 'The render did not finish: ' + String(r.run.error || '').slice(-600) }); return save(); }
    x.error = String(r.run.error || 'No pictures came back.'); x.crashes = (x.crashes || 0) + 1; say(x, 'machine', 'The code stopped on the render machine. They repair it.');
    if (x.crashes > 5) { Object.assign(x, { crashes: 0, back: 'build', stage: 'stopped', why: 'The code stopped five times in a row:\n' + x.error.slice(-600) }); return save(); }
    return to(x, 'build');
  }
  x.crashes = x.lost = x.over0 = 0; if (x.whole && r.run.ranges?.length) x.ranges = r.run.ranges; if (stage === 'motion') x.unjoined = 0; if (stage !== 'stills') x.version = r.sha;
  if (stage === 'stills') return to(x, 'look');
  if (stage === 'motion') {
    const dead = [].concat(r.run.same || []), not = x.marks.filter((m) => !m.done && !m.late && dead.some((t) => t >= m.from - 0.05 && t <= m.to + 0.05));       // these shots came out exactly as before: that needs no Claude to see
    if (not.length && (x.blank = (x.blank || 0) + 1) < 2) { x.todo = not.map((m) => ({ n: m.n, what: 'nothing changed in the picture there: it came out exactly as before' })); say(x, 'machine', `Nothing changed at ${not.length === 1 ? 'number' : 'numbers'} ${not.map((m) => m.n).join(', ')}, so it goes back to Gemini. Claude was not asked.`); return to(x, 'build'); }
    return to(x, 'judge');
  }
  await cloud.leave(place(x, 'code')).catch(() => {}); say(x, 'machine', 'It is in the episode now, in full quality.'); to(x, 'kept');
}

const brief = ({ map, session, base, from0, sha, parts, ...x }) => ({ ...x, code: !!sha, doing: x.doing, plan: undefined });
/** What is left, learnt from the fixes that went through already. */
function left() {
  const T = list.filter((x) => x.took).map((x) => x.took), W = list.filter((x) => AT_WORK.includes(x.stage) || ['around', 'stills', 'motion'].includes(x.stage)).filter((x) => x.stage !== 'understand');
  if (!T.length || !W.length) return null;
  const one = T.reduce((a, b) => a + b, 0) / T.length, by = {}; for (const x of W) by[x.chapter] = (by[x.chapter] || 0) + one * (1 - progress(x) / 100);
  return Math.max(...Object.values(by));
}
const state = () => ({ paused, away: away && { code: away.code, at: away.at, night: !!away.night, ready: !!away.at }, left: left(), list: list.map((x) => ({ ...brief(x), doing: x === talking ? x.doing : undefined, pct: progress(x) })), writer: settings().models?.geminiFix || '' });
module.exports = { pause: mine(pause), bundle: mine(bundle), isPaused: () => paused, start, bus, film, mark: mine(mark), again: mine(again), choose: mine(choose), decide: mine(decide), moveOut, moveIn, stayHere, lend, unpack, goods, papers, hush, rest: () => { resting = true; }, state, busy: () => !!talking, working: () => !away && !paused && list.some((x) => AT_WORK.includes(x.stage) || CLOUD.includes(x.stage)), waiting: () => list.some((x) => AT_WORK.includes(x.stage) && x.retryAt > Date.now() - 3600000), file: (id, n) => { const p = /^[a-z0-9-]+$/.test(id) && ['before.jpg', 'around.jpg', 'scene.jpg', 'wish.jpg', 'now.jpg'].includes(n) ? path.join(DIR, id, n) : ''; return p && fs.existsSync(p) ? { path: p, type: 'image/jpeg' } : null; }, _test: (o) => { run = o.run || run; every = o.every || every; if (o.list) list = o.list; return { list, step: STEP, ownMemory, times }; }, tick };
