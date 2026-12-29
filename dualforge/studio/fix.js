'use strict';
// "Fix the film": the person marks a wrong moment and says what is wrong. Gemini understands it and films an AI version; the
// person picks one; GitHub takes pictures of the film round it; Claude plans the Blender version; Gemini challenges the plan, writes the code and pushes it; GitHub renders;
// Gemini looks at its own pictures and corrects itself; Claude marks the moving shot; the person decides.
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { EventEmitter } = require('events');
const cli = require('./cli');
const cloud = require('./cloud');
const media = require('./media');

const bus = new EventEmitter();
const AT_WORK = ['understand', 'line', 'scout', 'plan', 'answer', 'build', 'look', 'judge', 'hand'];      // one of the two is busy with it, on this computer
const MID = ['around', 'plan', 'answer', 'build', 'stills', 'look', 'motion', 'judge', 'hand'];               // its code is being changed: one at a time in each chapter
const CLOUD = ['around', 'stills', 'motion', 'final'];                                         // the render machines have it
const LOOKS = 3, JUDGES = 3, AGAIN = [0.3, 2, 10, 30];                                             // minutes until it tries by itself again
const REFUSED = /auto-denied|no output produced|headless mode cannot prompt/i;
let DIR, F, settings, list = [], talking = null, run = cli.run, every = 15000;

function start(dir, getSettings) {
  DIR = path.join(dir, 'fix'); F = path.join(DIR, 'list.json'); settings = getSettings;
  fs.mkdirSync(DIR, { recursive: true });
  try { list = JSON.parse(fs.readFileSync(F, 'utf8')); } catch { list = []; }
  for (const x of list) if (x.stage === 'stopped' && AT_WORK.includes(x.back) && REFUSED.test(x.why || '')) { x.stage = x.back; delete x.why; x.tries = 0; }   // stopped by a refused command: the Studio handles that itself now
  spent();
  const early = ['around', 'plan', 'answer'];                                    // begun by an older Studio and not built yet: first sort out what matters in the clip
  for (const x of list) if (!x.take && x.understood) { if (early.includes(x.stage)) x.stage = 'scout'; else if (x.stage === 'stopped' && early.includes(x.back)) x.back = 'scout'; if (early.includes(x.next)) x.next = 'scout'; }
  try { away = JSON.parse(fs.readFileSync(AWAY(), 'utf8')); } catch { away = null; }
  setInterval(tick, every).unref(); setTimeout(tick, 2000).unref();
}
function save() { fs.writeFileSync(F + '.tmp', JSON.stringify(list)); fs.renameSync(F + '.tmp', F); bus.emit('fix'); }
// how far a fix is, in per cent: every step has its share, and inside a step the clock (or GitHub's machines) moves it. It never goes back,
// also when the two send it round once more.
const SHARE = { understand: [2, 8, 2], choose: [10, 10, 1], line: [10, 10, 1], scout: [11, 18, 4], around: [18, 20, 2], plan: [20, 30, 4], answer: [30, 38, 4], build: [38, 54, 8], stills: [54, 64, 7], look: [64, 69, 3], motion: [69, 84, 12], judge: [84, 90, 3], hand: [90, 93, 5], final: [2, 99, 25] };
function progress(x) {
  if (x.stage === 'ready' || x.stage === 'kept') return 100;
  let [a, b, mins] = x.stage === 'around' && !x.understood ? [0, 2, 2] : SHARE[x.stage] || [0, 0, 1];
  if (x.judges && ['build', 'motion', 'judge', 'hand', 'stills', 'look'].includes(x.stage)) { const n = Math.min(3, x.judges); a = 84 + n * 4; b = a + 4; }   // a round after Claude's mark
  if (x.queued || x.inLine) return Math.max(a, x.pct || 0);
  const M = x.machines, k = M?.of ? 0.1 + 0.8 * M.done / M.of : 1 - Math.exp(-(Date.now() - x.since) / 60000 / mins);
  return Math.min(99, Math.round(Math.max(x.pct || 0, a + (b - a) * k)));
}
const get = (id) => { const x = list.find((y) => y.id === id); if (!x) throw new Error('I can\'t find that fix.'); return x; };
const place = (x, ...p) => path.join(DIR, x.id, ...p);
const say = (x, who, text) => { if (who === 'gemini' && x === talking && standing()) who = 'claude'; x.talk.push({ who, text: String(text).slice(0, 4000), at: Date.now() }); save(); };
const to = (x, stage) => { x.pct = progress(x); if (stage === 'understand') x.pct = 0; delete x.machines; x.stage = stage; x.since = Date.now(); if (stage === 'ready') { x.built = x.since; if (x.began) { x.took = x.since - x.began; delete x.began; } } if (stage === 'plan' || stage === 'build') x.began ||= x.since; delete x.why; delete x.retryAt; save(); setTimeout(tick, 50); };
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
const tip = (x, c) => list.filter((y) => y !== x && y.chapter === x.chapter && ['ready', 'final', 'kept'].includes(y.stage) && y.sha && y.version && y.from0 === c.sha0).sort(newer)[0];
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
  const x = { id, chapter: c.id, name: c.name, from, to: end, words: words.slice(0, 3000), circled: !!d.circled, stage: 'around', since: Date.now(), ai: d.ai !== false && !d.direct, ...(d.direct ? { direct: true } : {}), talk: [], at: Date.now(), round: 0, looks: 0, judges: 0, from0: c.sha0, base: c.sha, video: c.video, branch: c.branch, look: c.look, prep: c.prep };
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
/** The person chose a clip (or none): from here it goes by itself until the Blender version is there. */
function choose(d) {
  const x = get(d.id);
  if (x.stage !== 'choose') throw new Error('This one is not waiting for a choice.');
  const pic = d.clip ? picture(d.sheet) : null;
  if (d.clip && !pic) throw new Error('I could not take the pictures of that clip. Play it once, then choose it again.');
  if (pic) fs.writeFileSync(place(x, 'wish.jpg'), pic); else fs.rmSync(place(x, 'wish.jpg'), { force: true });
  x.clip = d.clip || null; x.liked = String(d.words || '').trim().slice(0, 2000);
  if (x.liked) say(x, 'you', x.liked);
  to(x, 'scout');
}
async function decide(d) {
  const x = get(d.id), note = String(d.note || '').trim();
  if (d.what === 'drop') { if (talking === x) { x.halt = true; cli.kill(x.child); } cloud.leave(place(x, 'code')).catch(() => {}); list = list.filter((y) => y !== x); save(); fs.rmSync(place(x), { recursive: true, force: true }); return; }
  if (d.what === 'stop') { if (talking === x) { x.halt = true; cli.kill(x.child); } else if (x.stage !== 'stopped') { delete x.retryAt; x.back = x.stage; x.stage = 'stopped'; x.why = 'You stopped it.'; save(); } return; }
  if (d.what === 'go') { if (x.stage !== 'stopped') return; delete x.halt; const b = x.back || 'scout'; if (b === 'final') { x.queued = true; return to(x, b); } if (!MID.includes(b)) return to(x, b); x.next = b; return to(x, 'line'); }
  if (x.stage !== 'ready') throw new Error('The Blender version is not ready yet.');
  if (d.what === 'keep') { to(x, 'final'); x.pct = 0; x.queued = true; save(); return; }
  if (d.what === 'change') { if (note.length < 4) throw new Error('Say what should still change.'); say(x, 'you', note); Object.assign(x, { todo: [{ what: note }], looks: 0, judges: 0, notes: [...(x.notes || []), note], next: !x.take && /\b(look|design|colou?rs?|shape|skin|texture|redesign)\b/i.test(note) ? 'scout' : 'build' }); to(x, 'line'); x.pct = 0; save(); return; }
  throw new Error('I don\'t know that button.');
}

// ---- the road
/** Built anew from the code of its chapter; what the person said and chose stays. */
function fresh(y) { Object.assign(y, { stage: 'line', since: Date.now(), looks: 0, judges: 0, verdicts: [], session: null, base: null, built: 0, pct: 11 }); for (const k of ['next', 'back', 'why', 'retryAt', 'plan', 'todo', 'error', 'sha', 'version', 'began', 'machines', 'passed', 'open', 'unjoined', 'inLine', 'queued']) delete y[k]; }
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
    const text = JSON.stringify({ v: 1, repo: settings().repo, list, files, lessons: fs.existsSync(L) ? fs.readFileSync(L, 'utf8') : '', writer: M.geminiFix || '', effort: settings().geminiFixEffort || '' });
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
async function hush() { const x = talking; if (!x) return; const was = x.stage; x.halt = true; cli.kill(x.child); for (let i = 0; talking && i < 60; i++) await new Promise((r) => setTimeout(r, 500)); if (x.stage === 'stopped') { x.stage = x.back || was; delete x.why; delete x.back; } }
/** The pictures and notes of all fixes: {'<fix>/<file>': bytes}. */
function papers() { const o = {}; for (const y of list) for (const n of fs.existsSync(place(y)) ? fs.readdirSync(place(y)) : []) if (PAPER.test(n)) o[`${y.id}/${n}`] = fs.readFileSync(place(y, n)); return o; }
const PAPER = /^[\w-]+\.(jpg|patch|json|md|txt)$/;
const goods = () => ({ list, lessons: fs.existsSync(lessonsF()) ? fs.readFileSync(lessonsF(), 'utf8') : '' });
/** What another Studio packed: {list, files (base64), lessons}. */
async function unpack(p) {
  if (talking && p.list.some((y) => y.id === talking.id)) throw new Error('One of these fixes is being worked on here already.');
  for (const y of p.list) if (!/^[a-z0-9-]+$/.test(y.id)) throw new Error('This parcel is broken.');
  for (const [n, t] of Object.entries(p.files)) { const [id, f] = n.split('/'); if (!p.list.some((y) => y.id === id) || !PAPER.test(f || '')) continue; fs.mkdirSync(path.join(DIR, id), { recursive: true }); fs.writeFileSync(path.join(DIR, id, f), Buffer.from(t, 'base64')); }
  if (p.lessons) fs.writeFileSync(path.join(DIR, 'lessons.json'), p.lessons);
  const got = new Set(p.list.map((y) => y.id)); for (const y of p.list) await cloud.leave(place(y, 'code')).catch(() => {});
  list = p.all ? p.list : [...p.list, ...list.filter((y) => !got.has(y.id))]; resting = true;
  for (const y of p.list) {                                                             // the code half written stayed behind: that one is built again; all that is built or chosen stays
    delete y.checking; y.session = null; fs.mkdirSync(place(y), { recursive: true });
    const s = y.stage === 'stopped' ? y.back : y.stage;
    if (['stills', 'look', 'motion', 'judge', 'hand'].includes(s) && y.sha && y.sha !== y.base && y.plan) {                  // its code is on GitHub already: it goes on right there
      try { await cloud.workspace(place(y, 'code'), y.sha, 'fix/' + y.id, PARTS(y)); await cli.hide(place(y, 'code')); continue; } catch { /* then it is built again */ }
    }
    if (MID.includes(s) && !(s === 'around' && !y.understood)) { fresh(y); say(y, 'machine', 'It goes on in this Studio now. This one was half way, so its Blender code is written again.'); }
  }
  spent(); away = null; fs.rmSync(AWAY(), { force: true }); adopted = false; resting = false; save(); setTimeout(tick, 50);
}
/** Handed over to GitHub (night.js), and back. */
async function lend(send) { if (away) throw new Error('Your fixes are somewhere else already.'); away = { night: true, code: '' }; try { await hush(); await send(goods(), papers()); away = { night: true, at: Date.now() }; fs.writeFileSync(AWAY(), JSON.stringify(away), { mode: 0o600 }); save(); } catch (e) { away = null; save(); setTimeout(tick, 50); throw e; } }
let resting = false;
function stayHere() { away = null; fs.rmSync(AWAY(), { force: true }); cloud.unpark().catch(() => {}); for (const y of list) if (MID.includes(y.stage) && y.stage !== 'around' && !fs.existsSync(place(y, 'code', '.git'))) fresh(y); save(); setTimeout(tick, 50); }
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
// Work never waits for one of the two: when Gemini has nothing left, Claude does Gemini's part too, until Gemini is back (settings.standIn).
let without = 0, tiredClaude = 0, subbing = false;
const standing = () => subbing, REST = 60 * 60000;
/** Stopped by an older Studio only because the plan was used up for some hours: that was never a fault of the fix. */
function spent() { for (const x of list) if (x.stage === 'stopped' && AT_WORK.includes(x.back) && x.why !== 'You stopped it.' && cli.LIMIT.test(x.why || '')) { x.stage = x.back; x.since = Date.now(); x.tries = 0; delete x.why; delete x.auto; delete x.autoAt; delete x.retryAt; } }
/** Stopped or without a clip, and unstick() will still take it up again: whoever works here must not go home. */
const later = (x) => !!settings().standIn && (x.stage === 'choose' || (x.stage === 'stopped' && x.why !== 'You stopped it.' && !((x.auto || 0) >= 3)));
/** Nobody has to press anything: what stopped by itself is tried again a few times, and a fix that waits for a clip nobody can film there goes on from the words. */
function unstick() {
  if (!settings().standIn) return;
  const H = 3600000, now_ = Date.now();
  for (const x of list) {
    if (x.stage === 'stopped' && x.why !== 'You stopped it.' && now_ - x.since > 2 * H && !((x.auto || 0) >= 3) && !(x.autoAt > now_ - 2 * H)) {
      x.auto = (x.auto || 0) + 1; x.autoAt = now_; say(x, 'machine', 'It had stopped. I start it again by myself.'); decide({ id: x.id, what: 'go' }).catch(() => {});
    } else if (x.stage === 'choose' && now_ - x.since > 12 * H) { say(x, 'machine', 'No clip was chosen, so they build it from your words. You can still say what should change when it is there.'); to(x, 'scout'); }
  }
}
async function tick() {
  if (!DIR || adopted === null || away || resting) return;
  if (!adopted && !talking && list.length) { adopted = null; try { await Promise.race([adopt(), new Promise((_, n) => setTimeout(() => n(new Error('slow')), 60000).unref())]); } catch { /* no network: at the next start */ } adopted = true; }
  for (const x of list.filter((y) => CLOUD.includes(y.stage) && !y.checking)) { x.checking = true; Object.defineProperty(x, 'checking', { enumerable: false }); wait(x).catch((e) => { x.trouble = e.message; }).finally(() => { x.checking = false; }); }
  if (talking) return;
  unstick();
  const line = (x) => ['line', 'scout'].includes(x.stage), waits = (x) => line(x) && list.some((y) => y !== x && y.chapter === x.chapter && ((MID.includes(y.stage) && !(y.stage === 'around' && !y.understood)) || (line(y) && !(y.retryAt > Date.now()) && y.at < x.at)));
  for (const x of list) { const w = waits(x); if (!!x.inLine !== w) { x.inLine = w; save(); } }
  const x = list.filter((y) => AT_WORK.includes(y.stage) && !(y.retryAt > Date.now()) && !y.inLine).sort((a, b) => a.since - b.since || a.at - b.at)[0];
  if (!x) return;
  talking = x; const was = x.stage; subbing = !!settings().standIn && without > Date.now() && !(tiredClaude > Date.now());
  let went = 'ok'; const by = subbing ? 'claude' : 'gemini'; if (x.session && (x.sessionBy || 'gemini') !== by) x.session = null; x.sessionBy = by;
  if (subbing && !x.stood && ['understand', 'scout', 'answer', 'build', 'look'].includes(was)) { x.stood = true; say(x, 'machine', 'Google\'s free share for Gemini is used up for now, so Claude does Gemini\'s part here too. Nothing waits.'); }
  if (!subbing && x.stood) delete x.stood;
  try { await STEP[was](x); } catch (e) {
    went = `${e.who || 'the step'}: ${e.kind || 'failed'}`;
    if (e.kind === 'limit' && e.who === 'claude') tiredClaude = Date.now() + 30 * 60000;
    if (x.halt || e.kind === 'stop') { Object.assign(x, { halt: false, back: was, stage: 'stopped', why: 'You stopped it.' }); }
    else if (e.kind === 'limit' && e.who === 'gemini' && settings().standIn && !(tiredClaude > Date.now())) {                 // at once, with the other one
      without = Date.now() + REST; x.session = null; if (was === 'build' && !x.broken) await clean(place(x, 'code')).catch(() => {});
    }
    else if (e.kind === 'limit') { x.retryAt = Date.now() + 30 * 60000; x.why = 'Its plan has nothing left for now. I try again by myself every half hour.'; }
    else if (!['login', 'missing'].includes(e.kind) && (x.tries || 0) < AGAIN.length) { const m = AGAIN[x.tries || 0]; x.tries = (x.tries || 0) + 1; x.retryAt = Date.now() + m * 60000; x.why = `That did not work. I try again by myself ${m < 1 ? 'in a moment' : `in ${m} minutes`} (${x.tries} of ${AGAIN.length}); you don't have to do anything.\n` + e.message.slice(0, 500); }
    else Object.assign(x, { tries: 0, back: was, stage: 'stopped', why: e.kind === 'login' || e.kind === 'missing' ? 'One of the two is not signed in or not installed. See “Settings & check”, then press Carry on.\n' + e.message.slice(0, 400) : e.message.slice(0, 1200) });
    if (list.includes(x)) save();
  }
  bus.emit('step', `${x.id} ${was}${by === 'claude' ? ' (Claude for both)' : ''}: ${went}, now ${x.stage}${x.retryAt > Date.now() ? ', again in ' + Math.ceil((x.retryAt - Date.now()) / 60000) + ' min' : ''}`);
  if (x.stage !== was) x.tries = 0;
  delete x.child; subbing = false; talking = null; setTimeout(tick, 50);
}
async function ask(x, who, prompt, o = {}) {
  const small = subbing && who === 'gemini' && o.mode !== 'edit' && !o.session; if (subbing && who === 'gemini') who = 'claude';
  const S = settings(), M = S.models || {}, g = who === 'gemini', W = /gemini/i.test(M.geminiFix || '') ? M.geminiFix : '';   // (the writer is always a Gemini: Claude judges it)
  const r = await run({ who, prompt, cwd: o.cwd || place(x), mode: o.mode || 'read', lean: true, session: o.session, keep: o.keep, minutes: Math.max(30, S.minutes || 30), settings: S, model: g ? (o.light ? M.geminiRead : W || M.geminiBuild) : small ? M.claudeLight || M.claudeBig : M.claudeBig || M.claudeLight, effort: g ? (o.light || /-(low|medium|high|xhigh|max|extra)$/.test(W) ? '' : W ? S.geminiFixEffort || S.geminiEffort : S.geminiEffort) : S.claudeEffort,
    hold: (c) => { Object.defineProperty(x, 'child', { value: c, enumerable: false, configurable: true, writable: true }); }, onLog: (t) => { Object.defineProperty(x, 'doing', { value: String(t).slice(0, 90), enumerable: false, configurable: true, writable: true }); bus.emit('fix'); } }).catch((e) => { e.who = who; throw e; });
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
  return { cast: bullets(f.cast), rules: bullets(f.rules), text: `${x.name} of an animated movie (Minecraft meets Roblox, made in Blender). ${x.whole ? 'The person marked' : 'The moment is'} ${x.from.toFixed(2)} s to ${x.to.toFixed(2)} s of the chapter.\n\nTHE STORY (every line of the chapter, and the beats round the moment):\n${around(tl, x.from, x.to)}\n\nTHE PERSON SAYS IS WRONG, in their own words:\n${x.words}${x.wish ? '\nAnd then, about the AI version: ' + x.wish : ''}${x.liked ? '\nAbout the clip they chose: ' + x.liked : ''}${(x.notes || []).length ? '\nAnd about the Blender version:\n' + bullets(x.notes) : ''}${both(x).length ? '\n\nEARLIER FIXES ALREADY CHANGED SOME OF THESE SECONDS. What they asked for must stay true:\n' + bullets(both(x)) : ''}${taken(x)}\n\n${x.whole ? LOOK(x) : SCOPE}` };
}
const SCOPE = `THIS IS A CORRECTION, NOT A NEW SCENE. Change only the thing the person says is wrong, for as long as it is wrong. The camera, the framing, the staging, the light, the timing and everybody else stay exactly as the film has them, unless the person asks for that. A chosen clip shows how the wrong thing should feel; it is not a reason to change the rest. The smallest change that really solves it is the best one. The moment begins and ends on the film's own pictures: at its first and last picture (unless the shot changes there) everything is where the film has it, so that nobody can see where it was put in.`;
/** A new look for someone is no moment: it holds in every shot of the chapter, and only the look changes. */
const bare = (x) => x.whole.who.replace(/^the /, '');
const LOOK = (x) => `THIS IS A NEW LOOK FOR ${x.whole.who.toUpperCase()}, IN THE WHOLE CHAPTER, NOT A NEW SCENE. Everybody must see one and the same ${bare(x)} in every shot, near and far, from its first picture to its last; the marked seconds are only where the person noticed it. Change its shape, its surfaces, its colours, its details, and nothing else: where it is, how it moves, how big it is, where others sit on it, touch it or are hit by it, the cameras, the light, the timing and everybody else stay exactly as the film has them. It must still be known at once as the same ${bare(x)} of this film, and belong to this film's block worlds, also when the clip shows it in another style. If an earlier fix already gave it a new look, that look is the base: change only what these words add to it.`;
/** What matters in the person's words and clip, and what is only by chance in it: an AI clip is an idea, never a plan. */
const taken = (x) => x.take?.length ? `\n\nWHAT MATTERS IN THE PERSON'S WORDS${fs.existsSync(place(x, 'wish.jpg')) ? ' AND CLIP' : ''} (take this, and only this):\n${bullets(x.take)}${x.leave?.length ? `\nNOT TO BE TAKEN from the clip (chance, a mistake of the AI, or not asked for):\n${bullets(x.leave)}` : ''}` : '';
const both = (x) => (x.over || []).map((id) => list.find((y) => y.id === id)).filter((y) => y && (x.whole || y.whole || (y.from < x.to && y.to > x.from))).map((y) => y.whole ? `the whole chapter, a new look for ${y.whole.who}: ${y.words}${y.take?.length ? ' (' + y.take.join('; ').slice(0, 900) + ')' : ''}` : `${y.from.toFixed(2)}-${y.to.toFixed(2)} s: ${y.words}`);
const seen = (x) => `before.jpg is the moment as it is now, six pictures in order with their seconds${x.circled ? '; the person drew a red ring round the wrong part' : ''}.`;

const round_ = (x) => fs.existsSync(place(x, 'around.jpg')) ? `${fs.existsSync(place(x, 'scene.jpg')) ? ' scene.jpg is the whole scene it belongs to, two pictures of every shot: understand from it what happens, who is where, where they come from and what they do next.' : ''} around.jpg is the film round the moment, in order with the seconds; the pictures in a red frame are the ones the person marked.${x.cuts?.length ? ` The shot changes at ${x.cuts.map((t) => t.toFixed(2)).join(', ')} s.` : ''}` : '';
/** The same fault often goes on after the marked half second, also into the next shot. Then the correction does too (12 seconds at most). */
function bounds(x, since, until) {
  if (x.whole) return;
  const C = x.cuts || [], snap = (n) => Math.round(n * 24) / 24, old = [x.from, x.to], near = 3.5 / 24, mid = (x.from + x.to) / 2;
  const to_ = (t, ok) => C.filter((c) => Math.abs(c - t) <= near && ok(c)).sort((p, q) => Math.abs(p - t) - Math.abs(q - t))[0] ?? t;      // one stray picture of another shot is no moment
  let a = to_(x.from, (c) => c < mid), z = to_(x.to, (c) => c > mid);
  if (Number(since) > 0 && since < a - 0.05) a = to_(Math.max(0, x.from - 6, Number(since)), (c) => c < mid);
  if (Number(until) > z + 0.05) z = to_(Math.min(x.to + 6, a + 12, Number(until)), (c) => c > mid);
  a = snap(a); z = snap(z); if (z - a < 0.2 || z - a > 12.05 || (a === old[0] && z === old[1])) return;
  x.marked ||= old; x.from = a; x.to = z;
  if (z > old[1] + 0.2 || a < old[0] - 0.2) say(x, 'claude', `The same fault goes on outside the part you marked, so I correct it from ${a.toFixed(1)} to ${z.toFixed(1)} s. Else it would come straight back.`);
}
/** The same fault in other shots of the scene: each gets its own fix by itself, so that the person need not find and mark them all. */
function elsewhere(x, L) {
  if (x.of || x.whole) return;
  for (const e of [].concat(L || []).slice(0, 3)) {
    const snap = (n) => Math.round(Number(n) * 24) / 24, a = Math.max(0, snap(e?.from)), z = snap(e?.to), what = String(e?.what || '').slice(0, 600);
    if (!(z - a >= 0.2 && z - a <= 12) || Math.abs(a - x.from) > 40 || !what || list.some((y) => y.chapter === x.chapter && y.from < z && y.to > a)) continue;
    const id = `${x.chapter}-${String(Math.round(a * 10)).padStart(4, '0')}-${crypto.randomBytes(2).toString('hex')}`;
    const y = { id, of: x.id, chapter: x.chapter, name: x.name, from: a, to: z, words: `The same problem as at ${clock(x.from)} (“${x.words.slice(0, 1500)}”) also shows here: ${what}`, stage: 'scout', ai: false, talk: [], at: Date.now(), since: Date.now(), round: 0, looks: 0, judges: 0, from0: x.from0, base: null, video: x.video, branch: x.branch, look: x.look, prep: x.prep, understood: what, keep: x.keep, liked: x.liked };
    fs.mkdirSync(place(y), { recursive: true }); if (fs.existsSync(place(x, 'wish.jpg'))) fs.copyFileSync(place(x, 'wish.jpg'), place(y, 'wish.jpg'));
    list.unshift(y); say(y, 'claude', `I found the same problem here while I was looking at ${clock(x.from)}: ${what}`); say(x, 'claude', `The same problem also shows at ${clock(a)}: ${what} I correct it there too, by itself.`);
  }
}

/** Before anything is built: what matters in the words and the clip, and whether it is one moment or a new look for someone in the whole chapter. */
async function sortOut(x, c) {
  const clip = fs.existsSync(place(x, 'wish.jpg')), old = x.whole?.who;
  const j = await askJson(x, 'gemini', `Open before.jpg${clip ? ' and wish.jpg' : ''} in this folder and look well. ${seen(x)}${clip ? ' wish.jpg is an AI clip the person chose, twelve pictures in order.' : ''}

This is ${x.name} of an animated movie (Minecraft meets Roblox, made in Blender).
THE PERSON'S WORDS: ${x.words}${x.wish ? '\nAbout the AI version: ' + x.wish : ''}${x.liked ? '\nAbout the clip they chose: ' + x.liked : ''}${(x.notes || []).length ? '\nLater: ' + x.notes.join(' / ') : ''}
WHAT WAS UNDERSTOOD: ${x.understood || '-'}${clip && x.prompt ? '\nTHE WORDS THE CLIP WAS MADE FROM: ' + x.prompt : ''}

1. What do they want to change? “look” if they want a character, creature, thing or place itself to look different (another design, shape, colour, texture, size of its parts): that must then be the same in the whole episode. “moment” for everything else (how something moves, acts, is filmed, lit or timed, or something that is wrong only here), and also when they say that it is only for this shot.
2. An AI clip is never taken literally. It is there for one idea; the rest of it is chance: another style, other people, another place, a wrong camera, extra limbs, effects nobody asked for. Sort out what carries what the person wants, in plain exact words that a builder can use without seeing the clip (for a look: the shapes, proportions, colours, surfaces, details; for a moment: the movement, the weight, the timing, the feeling), and what must not be taken.
Answer with one JSON object and nothing else, and write no file:
{"kind": "look" or "moment", "who": "for a look: whose, two or three words, like: the dragon", "take": ["3 to 8 things that matter"], "leave": ["what is in the clip and must not be taken; empty without a clip"]}`, (y) => /^(look|moment)$/.test(y.kind) && Array.isArray(y.take));
  x.take = j.take.map(String).filter(Boolean).slice(0, 10); x.leave = [].concat(j.leave || []).map(String).filter(Boolean).slice(0, 10);
  const who = String(j.who || '').replace(/[^\p{L}\p{N} '-]/gu, '').trim().slice(0, 40).replace(/^the\s+/i, 'the ');
  if (j.kind === 'look' && who) x.whole = { who: old || who, end: Math.round(c.end * 24) / 24 }; else { delete x.whole; delete x.ranges; }
  say(x, 'gemini', `${x.whole ? `A new look for ${x.whole.who}, in every shot of the episode, not only here. Everything else stays.\n` : ''}${clip ? 'The clip is an idea, not a plan. ' : ''}I take:\n${bullets(x.take)}${x.leave.length ? '\nI leave out:\n' + bullets(x.leave) : ''}`);
}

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
    to(x, x.direct ? 'scout' : 'choose');
  },
  // its turn in the row: if others were built since, it goes on upon their code, so that nothing of theirs is lost
  async line(x) {
    const { c } = await chapter(x.chapter), t = tip(x, c), next = x.next || 'scout';
    if (t && age(t) > (x.built || 0) && t.sha !== x.base) {
      if (!(t.over || []).includes(x.id)) return to(x, 'scout');                                 // they never saw its code: it is found and planned anew
      Object.assign(x, upon(x, t)); await cloud.workspace(place(x, 'code'), x.base, x.branch, PARTS(x)); await cli.hide(place(x, 'code'));
    }
    if (['around', 'stills', 'motion'].includes(next)) await order(x, next);
    to(x, next);
  },
  // Gemini finds the code of the moment, so that Claude only has to see those lines
  async scout(x) {
    const { c } = await chapter(x.chapter);                                        // (an earlier fix of this chapter may have been kept meanwhile)
    const t = tip(x, c), on = t ? upon(x, t) : { base: c.sha, video: c.video, at0: c.at, branch: c.branch, over: [] };
    if (!fs.existsSync(place(x, 'code', '.git')) || x.base !== on.base) { Object.assign(x, on, { from0: c.sha0, look: c.look, prep: c.prep, session: null }); await cloud.workspace(place(x, 'code'), x.base, x.branch, PARTS(x)); await cli.hide(place(x, 'code')); }
    await sortOut(x, c);
    const w = place(x, 'code'), f = await facts(x), W = x.whole;
    const j = await askJson(x, 'gemini', `You are the scout of a two-person team. The Blender code of this chapter is src/lookdev/${x.look} (it uses the other files in src/lookdev). ${W ? `${W.who} gets a new look in the whole chapter. Find everything that makes how it looks: where it is built (shapes, sizes, pivots), its materials and textures, everything that is changed on it later, what poses it, what in other places leans on its measures (a seat, a head, a hand that touches it), every shot in which it is seen, and how one frame is asked for` : `Find everything that makes the pictures between ${x.from.toFixed(2)} s and ${x.to.toFixed(2)} s: the shot, its camera, the poses and faces of everyone in it, what moves, the light, and how one frame is asked for`}. Change nothing.

${f.text}

Answer with one JSON object and nothing else, and write no file:
{"how": "how this moment is built today and how the code is laid out, 6 to 14 plain sentences with the real function names",
 "files": [{"path": "src/lookdev/...", "from": first line, "to": last line, "why": "a few words"}],
 "tools": ["helpers that already exist and that a better version should use: name, file, what it does, how it is called"],
 "traps": ["what breaks easily here"]}
At most 14 ranges, 140 lines each at most, the most important first. Someone else will see exactly these lines and nothing more.`, (y) => y.how && Array.isArray(y.files), { cwd: w });
    await clean(w);
    x.map = { how: String(j.how), files: j.files.slice(0, 14), tools: j.tools || [], traps: j.traps || [] };
    say(x, 'gemini', 'I found the code of this moment: ' + x.map.files.map((y) => `${path.basename(String(y.path))} ${y.from}-${y.to}`).slice(0, 6).join(', ')); const now_ = x.at0 || x.video;
    if (x.shown === now_ && !!x.wide === !!W && fs.existsSync(place(x, 'around.jpg'))) return to(x, 'plan');           // the film round it has not changed since
    await order(x, 'around'); to(x, 'around');
  },
  async plan(x) {
    const f = await facts(x), clip = fs.existsSync(place(x, 'wish.jpg'));
    const j = await askJson(x, 'claude', `You are the director of a two-person team. Your partner writes the Blender code: fast, strong and literal. Open the pictures before.jpg${round_(x) ? ', around.jpg, scene.jpg (if it is there)' : ''}${clip ? ' and wish.jpg' : ''} in this folder. ${seen(x)}${round_(x)}${clip ? ' wish.jpg is the AI clip the person chose, twelve pictures in order: it is an idea, made by an AI, not a scene to trace. Your partner sorted out below what matters in it; if it is wrong about that, correct it (take, leave).' : ''}${x.whole ? ' scene.jpg here is the whole chapter, two pictures of every shot.' : ''}

${f.text}

WHAT YOUR PARTNER UNDERSTOOD: ${x.understood}
MUST STAY: ${x.keep?.join('; ') || 'what is good now'}

THE CAST:
${f.cast}

THE RULES OF THIS FILM:
${f.rules}

HOW THE CODE WORKS TODAY (from the scout, who can be wrong):
${x.map.how}
HELPERS THERE:
${bullets(x.map.tools)}
TRAPS:
${bullets(x.map.traps)}

THE REAL LINES:
${cut(place(x, 'code'), x.map.files, 90000)}

${x.whole ? `This is a new look for ${x.whole.who} in the whole chapter: design it once, so well that it works in every shot, near, far, from every side and in every pose, and say in the plan exactly what it looks like: the shape of each part, sizes, colours, surfaces, what makes it stronger than before. It is built in one place, right where it is built today, and never per shot. Give in “shot” one entry for every shot in which it is seen (what to watch there), and leave since, until and elsewhere out.` : `The person marks where they noticed it; you see the whole. First find the cause, and look how far the fault goes: does the very same wrong thing also show just before or after the marked pictures, in this shot or on into the next? Then the correction covers it all (since, until), else it comes straight back. Does it show again in another shot of the scene, further away? Name that in elsewhere: it gets its own correction. Only the same fault, seen in the pictures, not other things you would do differently. If it is nowhere else, stay with the marked seconds.`}\nCheck the correction against the whole scene: everyone must still be where the next shot needs them, holding what they hold, and what happens must make sense with what came before.
Then plan the correction. The sound stays, so what is said and heard must still fit. The first and the last frame must join the film.
Answer with one JSON object and nothing else:
{"take": ["what matters in their words and clip, corrected where needed"], "leave": ["what is not to be taken from the clip"],
 "since": the second from which this fault shows, "until": the second at which it is gone,
 "elsewhere": [{"from": seconds, "to": seconds, "what": "the same fault in another shot: what is wrong there"}],
 "shot": [{"from": seconds, "to": seconds, "what": "what happens, the poses and faces, the weight", "camera": "where it is, how it moves, the lens, why"}],
 "code": "what to change where, step by step, with the real names and the helpers to use, and the traps; under 500 words",
 "stills": [${x.whole ? `eight seconds anywhere in the chapter, each in another shot in which ${x.whole.who} is seen: near, far, from the front, the side, below, wings or arms open, together with others` : `six seconds between ${x.from.toFixed(2)} and ${x.to.toFixed(2)} at which a picture shows whether it works`}],
 "done_when": ["what must be seen in the pictures, each with a clear yes or no"]}`, (y) => Array.isArray(y.shot) && y.code && Array.isArray(y.stills));
    for (const k of ['take', 'leave']) if (Array.isArray(j[k])) x[k] = j[k].map(String).filter(Boolean).slice(0, 10);
    bounds(x, j.since, j.until); elsewhere(x, j.elsewhere);
    x.plan = { shot: j.shot, code: String(j.code), done_when: [].concat(j.done_when || []).map(String), stills: times(x, j.stills) };
    say(x, 'claude', 'The plan: ' + x.plan.shot.map((s) => `${Number(s.from).toFixed(1)}-${Number(s.to).toFixed(1)} s: ${s.what} (${s.camera})`).join('\n')); to(x, 'answer');
  },
  // the other way round: Gemini marks Claude's plan, and may correct it or add to it
  async answer(x) {
    const f = await facts(x), w = place(x, 'code'); pictures(x, w);
    const j = await askJson(x, 'gemini', `Your partner, who can't open the code, made this plan for the moment. Now it is your turn to judge it: you will build it, and you know the code. Look at .dualforge/before.jpg${fs.existsSync(place(x, 'wish.jpg')) ? ' and .dualforge/wish.jpg (the clip the person chose)' : ''}, open the files the plan names and check every claim. Is it really what the person asked for? Does it solve the cause, everywhere it shows${x.whole ? ' in the chapter, with one look built in one place' : ' in these seconds'}, and still fit the whole scene (.dualforge/scene.jpg)? Does it change anything the person did not ask for (camera, staging, others)? Then take that out. Does it join the film at both ends? Is there a better way for the wrong thing itself, a wrong name, something the code can't do like that? Correct it, or add to it. If it is right, say so and leave it. Change no file yet.

${f.text}

THE RULES OF THIS FILM:
${f.rules}

THE PLAN:
${JSON.stringify(x.plan, null, 1)}

Answer with one JSON object and nothing else, and write no file:
{"mark": 1 to 10 for the plan, "changes": ["each thing you correct or add, and why, short"],
 "plan": {the whole plan again in the same form, with your corrections in it}}`, (y) => Array.isArray(y.changes) && (y.changes.length === 0 || y.plan?.code), { cwd: w });
    await clean(w);
    if (j.changes.length) { const p = j.plan; x.plan = { shot: Array.isArray(p.shot) ? p.shot : x.plan.shot, code: String(p.code), done_when: [].concat(p.done_when || x.plan.done_when).map(String), stills: times(x, p.stills || x.plan.stills) }; }
    say(x, 'gemini', `I give ${subbing ? 'the' : 'Claude\'s'} plan ${Number(j.mark) || '?'} out of 10. ` + (j.changes.length ? 'I changed or added:\n' + bullets(j.changes) : 'Nothing to correct: I build it as it is.')); to(x, 'build');
  },
  async build(x) {
    const f = await facts(x), w = place(x, 'code'), first = !x.session && !(x.sha && (x.todo || x.error)); pictures(x, w);
    const r = await ask(x, 'gemini', first ? `You are the animator and builder of a two-person team. Write the Blender code for this moment now, in the files of this folder. Don't propose: do it.

${f.text}

THE RULES OF THIS FILM:
${f.rules}

THE PLAN YOU TWO AGREED ON:
${JSON.stringify(x.plan, null, 1)}

HOW THE CODE WORKS TODAY:
${x.map.how}
${bullets(x.map.traps)}
${lessons().length ? '\nLEARNT FROM EARLIER SHOTS (you were marked down for these):\n' + bullets(lessons()) + '\n' : ''}
Look at .dualforge/before.jpg (now)${round_(x) ? ', .dualforge/around.jpg (the film round it, the marked pictures in red) and .dualforge/scene.jpg (its whole scene)' : ''}${fs.existsSync(place(x, 'wish.jpg')) ? ' and .dualforge/wish.jpg (the clip the person chose, an idea: only what is listed above as what matters counts, never its rest)' : ''} first, and open every file before you change it.
- Change only src/lookdev/${x.look}, and if it helps a new file src/lookdev/fix_${x.id.replace(/-/g, '_')}.py that it imports. No other file.
${x.whole ? `- Build the new look in one place, right after ${x.whole.who} is built today, so that every shot of the chapter has it by itself; nothing that depends on the second or the shot. Keep the names, the pivots and the measures that other code uses. Hide or replace old parts, don't leave both. Search for code that sets its materials, its shapes or what is hidden again in every frame (a glitch, a fade): it would wipe your look away, so let it give your parts their own materials back. No path, pose, camera, light or timing changes: the render machine draws the whole chapter and puts every shot that comes out different into the film. The command line must stay as it is.` : `- Only the pictures from ${x.from.toFixed(2)} to ${x.to.toFixed(2)} s may look different. Every other second must come out exactly as before: the render machine compares the pictures just before and after with the film, and sends it back if they differ or if it jumps there. If you change a path, a pose or a timing that later seconds also use, limit it to these seconds. The command line must stay as it is.`}
- Any frame can be asked for alone, on another machine, in any order: a frame depends only on its time. No random numbers without a fixed seed, nothing carried over from the frame before.
- Use the film's own characters, sets, light and helpers. Animate with real timing: wind-up, action, overshoot, settle; bodies lean, heads follow the eyes.
- Nothing from the internet, no keys, no running of other programs. You can't render here: you will get pictures back and correct it then.
When done, say in two or three sentences what you built.` : `${x.session ? '' : `You are the animator and builder of a two-person team. The Blender code of this moment is already built, in the files of this folder: read it first.\n\n${f.text}\n\nTHE RULES OF THIS FILM:\n${f.rules}\n\nTHE PLAN IT FOLLOWS:\n${JSON.stringify(x.plan, null, 1)}\n\n`}${x.error ? 'Your code stopped with this error on the render machine. Find the cause and repair it:\n' + x.error.slice(-3500) : `Correct these points in the code now${x.todoBy === 'claude' ? ' (your partner looked at the moving shot)' : ''}:\n${bullets(x.todo)}`}

The same limits as before: only src/lookdev/${x.look} and your own new file; only ${LIMIT(x)}; everything else stays. Don't answer a point by hiding it: solve it. If you think a point is wrong, say why and do what serves the film best. Say in two sentences what you changed.`, { cwd: w, mode: 'edit', session: x.session, keep: true });
    x.session = r.session || x.session || 'none'; if (x.session === 'none') x.session = null;
    const bad = await check(x, w);
    if (bad.nothing && x.whole && list.some((y) => y !== x && y.whole && (x.over || []).includes(y.id)) && (x.empty || 0) >= 1) {          // the earlier fix gave this look already
      Object.assign(x, { sha: x.base, version: x.at0, result: x.video, passed: true, open: [], summary: `An earlier fix already gave ${x.whole.who} this look in the whole episode, so there was nothing left to change here.` });
      say(x, 'gemini', r.text); return to(x, 'ready');
    }
    if (bad.length) {
      if (bad.nothing && (x.empty = (x.empty || 0) + 1) > 2) throw new Error((subbing ? 'Claude' : 'Gemini') + ' did not change the code. It said: ' + r.text.slice(0, 400));
      if ((x.broken = (x.broken || 0) + 1) > 4) { x.broken = 0; throw new Error('The code still does not hold after four tries:\n' + bullets(bad)); }
      x.todo = bad.map((what) => ({ what })); delete x.error; delete x.todoBy; save(); return;                    // straight back to it: this costs Claude nothing
    }
    x.empty = x.broken = 0; x.todo = null; delete x.error; delete x.todoBy; say(x, 'gemini', r.text);
    await push(x, w, subbing ? 'built by Claude' : 'built by Gemini'); const next = x.judges || x.unjoined ? 'motion' : 'stills'; await order(x, next); to(x, next);
  },
  // Gemini looks at what its own code drew
  async look(x) {
    const w = place(x, 'code'); pictures(x, w); x.looks++;
    const j = await askJson(x, 'gemini', `Your code was rendered. Open .dualforge/now.jpg: ${x.plan.stills.length} pictures with their seconds. Next to it: .dualforge/before.jpg (how it was)${fs.existsSync(place(x, 'wish.jpg')) ? ' and .dualforge/wish.jpg (an idea only)' : ''}.${taken(x)}
Be a hard judge of your own work, picture by picture: is it clearly better than before, is it what the person asked for (“${x.words.slice(0, 600)}”), is each point here true?
${bullets(x.plan.done_when)}
Look for: bodies through things or through each other, floating feet, hands that don't touch,${x.whole ? ` a ${bare(x)} that looks different from one picture to the next, old parts that show through, a rider or a hand that no longer fits it, a copy of the clip where only its idea was wanted,` : ''} a face that does not act, someone out of the picture, too dark or empty, stiff poses, a dull camera.
Answer with one JSON object and nothing else, and write no file: {"good": true or false, "problems": [{"what": "at which second, what is wrong", "fix": "what you will change"}]}`, (y) => typeof y.good === 'boolean', { cwd: w, session: x.session, keep: true });
    await clean(w);
    if (j.good || !j.problems?.length || x.looks >= LOOKS) { say(x, 'gemini', j.good ? 'I looked at my pictures: they hold. Now the moving shot.' : 'Now the moving shot. What I still see:\n' + bullets(j.problems)); await order(x, 'motion'); return to(x, 'motion'); }
    say(x, 'gemini', 'I looked at my own pictures and correct:\n' + bullets(j.problems)); x.todo = j.problems; to(x, 'build');
  },
  async judge(x) {
    const f = await facts(x), clip = fs.existsSync(place(x, 'wish.jpg')); x.judges++;
    const j = await askJson(x, 'claude', `You are the director. Your partner built this moment in Blender. Open the pictures in this folder: ${x.whole ? 'now.jpg shows the shots of the chapter that changed, in pairs: the one marked “film” is the film as it was, the one right after it is the same picture with the new look.' : 'now.jpg is the new version, up to twelve pictures in order with their seconds; the ones marked “film” are the film just before and after it.'} ${seen(x)}${round_(x)}${clip ? ' wish.jpg is the AI clip the person chose: an idea, only what is listed below as what matters counts.' : ''}

${f.text}

THE RULES OF THIS FILM:
${f.rules}

IT WAS AGREED THAT:
${bullets(x.plan.done_when)}
${x.verdicts?.length ? '\nYOU ASKED BEFORE FOR:\n' + bullets(x.verdicts.at(-1).problems) : ''}

Mark it honestly: the person rejected earlier work because nobody did. Pass it only if the person's complaint is really solved, nothing else was changed that they did not ask for (compare the camera, the framing and everybody else with before.jpg), it flows out of the film and back into it, it makes sense in the whole scene (who is where, what they hold, what happens next), and nothing in it is broken. A strong new scene in the place of a small correction is a “fix”; so is anything copied from the clip that is not in the list of what matters.${x.whole ? ` It must be one and the same ${bare(x)} in every pair, and apart from it both pictures of a pair must be the same.` : ''} Name only what you can see, with the second.
Answer with one JSON object and nothing else:
{"mark": 1 to 10, "verdict": "pass" or "fix", "good": "what your partner did well, one sentence",
 "problems": [{"what": "at which second, what is wrong", "fix": "exactly what to do instead"}],
 "summary": "to the person, two plain sentences: what is different now",
 "lesson": "only if your partner made a mistake it will repeat: one general rule. Otherwise empty"}`, (y) => /^(pass|fix)$/.test(y.verdict));
    x.verdicts = [...(x.verdicts || []), { verdict: j.verdict, mark: Number(j.mark) || 0, problems: j.problems || [] }]; x.summary = String(j.summary || '');
    if (j.lesson) fs.writeFileSync(lessonsF(), JSON.stringify([...lessons().filter((l) => l !== j.lesson), String(j.lesson).slice(0, 300)].slice(-20)));
    say(x, 'claude', `${Number(j.mark) || '?'} out of 10. ${j.good || ''}${j.verdict === 'fix' ? '\nBack for:\n' + bullets(j.problems) : '\nIt passes.'}`);
    x.passed = j.verdict === 'pass'; x.open = x.passed ? [] : j.problems || [];
    if (x.passed || x.judges >= JUDGES || !x.open.length) return to(x, 'ready');
    x.todo = x.open; x.todoBy = 'claude'; to(x, x.judges === JUDGES - 1 ? 'hand' : 'build');                 // the last round is Claude's own hands
  },
  async hand(x) {
    const f = await facts(x), w = place(x, 'code'); pictures(x, w);
    const r = await ask(x, 'claude', `Your partner tried and these points are still open. Solve them yourself, with small exact edits in src/lookdev/${x.look}${fs.existsSync(path.join(w, 'src/lookdev', `fix_${x.id.replace(/-/g, '_')}.py`)) ? ` or src/lookdev/fix_${x.id.replace(/-/g, '_')}.py` : ''}, and nothing else:
${bullets(x.todo)}

.dualforge/now.jpg shows it as it is. Only ${LIMIT(x)} may change; a frame depends only on its time. Search for the function you need; don't read whole files.

${f.text}

Say in one sentence what you changed.`, { cwd: w, mode: 'edit' });
    const bad = await check(x, w);
    if (bad.length && !bad.nothing) { x.todo = bad.map((what) => ({ what })); return to(x, 'build'); }
    if (bad.nothing) { if (x.unjoined && !x.measured) { x.measured = true; await order(x, 'motion'); return to(x, 'motion'); } if (x.unjoined) throw new Error('Claude left the code as it was, and the moment still does not join the film.'); return to(x, 'ready'); }
    x.todo = null; say(x, 'claude', 'I corrected the last points by hand: ' + r.text); await push(x, w, 'last corrections by Claude'); await order(x, 'motion'); to(x, 'motion');
  }
};
const PARTS = (x) => ['/src/', '/tools/', '/story/', '/CLAUDE.md', `/${x.prep}/timeline.json`];
const LIMIT = (x) => x.whole ? `the look of ${x.whole.who}, the same in every shot` : `${x.from.toFixed(2)} to ${x.to.toFixed(2)} s`;
const times = (x, L) => { const [lo, hi] = x.whole ? [0, x.whole.end - 0.1] : [x.from, x.to], n = [...new Set([].concat(L || []).map(Number).filter((t) => t >= lo - 0.01 && t <= hi + 0.01).map((t) => Math.round(t * 24) / 24))].sort((a, b) => a - b).slice(0, 8); return n.length >= 3 ? n : [0.04, 0.23, 0.42, 0.6, 0.78, 0.96].map((k) => Math.round((x.from + (x.to - x.from) * k) * 24) / 24); };
function pictures(x, w) { const d = path.join(w, '.dualforge'); fs.mkdirSync(d, { recursive: true }); for (const n of ['before.jpg', 'around.jpg', 'scene.jpg', 'wish.jpg', 'now.jpg']) if (fs.existsSync(place(x, n))) fs.copyFileSync(place(x, n), path.join(d, n)); }
const git = async (w, ...a) => { const r = await cli.execP('git', [...(cli.WIN ? ['-c', 'core.longpaths=true'] : []), '-C', w, ...a], { timeout: 180000, env: { ...process.env, GIT_TERMINAL_PROMPT: '0' } }); if (r.code) throw new Error('git: ' + (r.err || r.out).replace(/:\/\/[^@/\s]*@/g, '://').trim().slice(-400)); return r.out.trim(); };
async function clean(w) { await git(w, 'reset', '-q', '--hard', 'HEAD'); await git(w, 'clean', '-fdq'); }
function cut(w, files, cap) {
  const out = []; let left = cap;
  for (const y of files) {
    const p = path.resolve(w, String(y.path || '')); if (!p.startsWith(path.join(w, 'src') + path.sep) || !fs.existsSync(p) || !fs.statSync(p).isFile() || !fs.realpathSync(p).startsWith(fs.realpathSync(w) + path.sep)) continue;
    const L = fs.readFileSync(p, 'utf8').split(/\r?\n/), a = Math.max(1, +y.from || 1), z = Math.min(L.length, Math.max(a, +y.to || a + 140));
    const t = L.slice(a - 1, z).map((l, i) => `${a + i}\t${l.slice(0, 300)}`).join('\n').slice(0, left); left -= t.length;
    out.push(`=== ${y.path}, lines ${a}-${z} of ${L.length} (${y.why || ''})\n${t}`); if (left <= 0) break;
  }
  return out.join('\n\n');
}
/** The machine's own checks: only the two allowed files, and Python must be able to read them. */
async function check(x, w) {
  const mine = [`src/lookdev/${x.look}`, `src/lookdev/fix_${x.id.replace(/-/g, '_')}.py`], bad = [];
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
  await git(w, ...who, 'commit', '-q', '--no-verify', '-m', `${x.name}, ${x.from.toFixed(2)}-${x.to.toFixed(2)} s: ${x.words.split('\n')[0].slice(0, 80)}\n\nA fix from DualForge Studio, planned by Claude and Gemini, ${by}.`);
  x.sha = await git(w, 'rev-parse', 'HEAD'); await cloud.pushCode(w, x.sha, 'fix/' + x.id);
}
const seenAt = (x) => [...(x.plan?.shot || []).map((s) => (Number(s.from) + Number(s.to)) / 2), ...(x.plan?.stills || [])].filter((t) => t >= 0 && t < x.whole.end).slice(0, 60);
async function order(x, kind) {
  let { sha, video, at0 } = x;
  if (kind === 'around') sha = x.base;                                                           // (nothing is built yet)
  if (kind === 'final') {                                                                        // into the episode as it is kept now, with the newest code that holds this fix
    const { c } = await chapter(x.chapter); video = c.video; at0 = c.at;
    const z = list.filter((y) => y.chapter === x.chapter && y !== x && ['final', 'kept'].includes(y.stage) && (y.over || []).includes(x.id) && age(y) > age(x)).sort(newer)[0]; if (z) sha = z.sha;
  }
  x.round++; x.result = 'preview-fix-' + x.id; x.ordered = Date.now(); delete x.trouble; delete x.machines; save();
  await cloud.order(`fix-${x.id}-${x.round}`, { id: x.id, round: x.round, kind, sha, look: x.look, prep: x.prep, video, ...(at0 ? { at: at0 } : {}), ...(x.whole ? { whole: x.whole.end, seen: seenAt(x), ...(kind === 'final' ? { ranges: x.ranges || [] } : {}) } : {}), from: x.from, to: x.to, times: x.plan?.stills || [] });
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
    if (stage === 'around' && Date.now() - x.ordered > 20 * 60000) return to(x, x.understood ? 'plan' : 'understand');
    if (M?.over && (x.over0 = (x.over0 || 0) + 1) > 10 && (x.lost = (x.lost || 0) + 1) < 3) { x.over0 = 0; say(x, 'machine', 'GitHub ended without giving the pictures back. I ask it again.'); return order(x, stage); }   // nobody has to press anything
    if (Date.now() - x.ordered > (x.whole ? 9 : 4) * 3600000) { Object.assign(x, { back: stage, stage: 'stopped', why: 'GitHub gave no answer for hours. “Carry on” asks it again.' }); save(); } return; }
  cloud.done(`fix-${x.id}-${x.round}`).catch(() => {});
  if (stage === 'around') {                                                                      // without them it goes on all the same
    if (r.run.ok && r.sheet?.length) { fs.writeFileSync(place(x, 'around.jpg'), r.sheet); if (r.scene?.length) fs.writeFileSync(place(x, 'scene.jpg'), r.scene); if (!fs.existsSync(place(x, 'before.jpg'))) fs.writeFileSync(place(x, 'before.jpg'), r.sheet); x.cuts = [].concat(r.run.cuts || []).map(Number).filter((t) => t >= 0); x.shown = x.at0 || x.video; x.wide = !!x.whole; bounds(x); }
    return to(x, x.understood ? 'plan' : 'understand');
  }
  if (r.sheet?.length) fs.writeFileSync(place(x, 'now.jpg'), r.sheet);
  if (r.run.seam) {                                                                              // the code runs, but the moment does not fit into the film: back to them, never to the person
    x.unjoined = (x.unjoined || 0) + 1; x.todo = [{ what: String(r.run.error).slice(0, 2500) }];
    say(x, 'machine', x.whole ? String(r.run.error) + ' It goes back.' : 'I put it into the film and compared: it does not fit yet, so it goes back.\n' + String(r.run.error).split('\n').slice(1).join('\n'));
    if (x.unjoined > 6) { Object.assign(x, { unjoined: 1, back: 'hand', stage: 'stopped', why: 'After six tries it still does not fit into the film without a jump. “Carry on” lets them try again.' }); return save(); }
    return to(x, x.unjoined % 3 === 0 ? 'hand' : 'build');
  }
  if (!r.run.ok) {
    if (stage === 'final' || r.run.machine) { Object.assign(x, { stage: x.passed !== undefined ? 'ready' : 'stopped', back: 'build', since: Date.now(), why: 'The render did not finish: ' + String(r.run.error || '').slice(-600) }); return save(); }
    x.error = String(r.run.error || 'No pictures came back.'); x.crashes = (x.crashes || 0) + 1; say(x, 'machine', 'The code stopped on the render machine. They repair it.');
    if (x.crashes > 5) { Object.assign(x, { crashes: 0, back: 'build', stage: 'stopped', why: 'The code stopped five times in a row:\n' + x.error.slice(-600) }); return save(); }
    return to(x, 'build');
  }
  x.crashes = x.lost = x.over0 = 0; if (x.whole && r.run.ranges?.length) x.ranges = r.run.ranges; if (stage === 'motion') { x.unjoined = 0; delete x.measured; } if (stage !== 'stills') x.version = r.sha;
  if (stage === 'stills') return to(x, 'look');
  if (stage === 'motion') { x.moment = true; return to(x, 'judge'); }
  await cloud.leave(place(x, 'code')).catch(() => {}); say(x, 'machine', 'It is in the episode now, in full quality.'); to(x, 'kept');
}

const brief = ({ map, session, base, from0, sha, ...x }) => ({ ...x, code: !!sha, doing: x.doing, shot: x.plan?.shot, plan: undefined });
/** What is left, learnt from the fixes that went through already. */
function left() {
  const T = list.filter((x) => x.took).map((x) => x.took), W = list.filter((x) => AT_WORK.includes(x.stage) || ['around', 'stills', 'motion'].includes(x.stage)).filter((x) => x.stage !== 'understand');
  if (!T.length || !W.length) return null;
  const one = T.reduce((a, b) => a + b, 0) / T.length, by = {}; for (const x of W) by[x.chapter] = (by[x.chapter] || 0) + one * (1 - progress(x) / 100);
  return Math.max(...Object.values(by));
}
const state = () => ({ away: away && { code: away.code, at: away.at, night: !!away.night, ready: !!away.at }, left: left(), list: list.map((x) => ({ ...brief(x), doing: x === talking ? x.doing : undefined, pct: progress(x) })), writer: settings().models?.geminiFix || '' });
module.exports = { start, bus, film, mark: mine(mark), again: mine(again), choose: mine(choose), decide: mine(decide), moveOut, moveIn, stayHere, lend, unpack, goods, papers, hush, rest: () => { resting = true; }, state, busy: () => !!talking, working: () => !away && list.some((x) => AT_WORK.includes(x.stage) || CLOUD.includes(x.stage) || later(x)), waiting: () => list.some((x) => later(x) || (AT_WORK.includes(x.stage) && x.retryAt > Date.now() - 3600000)), file: (id, n) => { const p = /^[a-z0-9-]+$/.test(id) && ['before.jpg', 'around.jpg', 'scene.jpg', 'wish.jpg', 'now.jpg'].includes(n) ? path.join(DIR, id, n) : ''; return p && fs.existsSync(p) ? { path: p, type: 'image/jpeg' } : null; }, _test: (o) => { run = o.run || run; every = o.every || every; if (o.list) list = o.list; return { list, step: STEP, unstick, without: () => without }; }, tick };
