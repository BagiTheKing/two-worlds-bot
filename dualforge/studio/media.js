'use strict';
// Pictures and videos by Gemini. Pictures: first with your own plan (through `agy`), else with your Google key. Videos: on
// your own plan (Gemini works Google's Flow page in a window of the Studio's own: flow.js), or with the key. Everything lands in data/media and stays on this computer.
const fs = require('fs');
const os = require('os');
const path = require('path');
const https = require('https');
const crypto = require('crypto');
const { EventEmitter } = require('events');
const cli = require('./cli');
const flow = require('./flow');

const API = 'https://generativelanguage.googleapis.com';
const TYPE = { png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', mp4: 'video/mp4', mov: 'video/quicktime', webm: 'video/webm' };
const SECOND = { '360p': 0.023, '720p': 0.07, '1080p': 0.105, '4k': 0.21 }, PICTURE = 0.07;   // dollars, about; shown as "about"
const SHAPES = ['16:9', '9:16', '1:1', '4:3', '3:4'];
const bus = new EventEmitter();
let DIR, KF, LF, settings, items = [], busy = 0, filming = null, stop = false, needs = '', call = request, brain;

function start(dir, getSettings) {
  DIR = path.join(dir, 'media'); KF = path.join(dir, 'google.key'); LF = path.join(DIR, 'list.json'); settings = getSettings; flow.init(dir);
  fs.mkdirSync(DIR, { recursive: true });
  try { items = JSON.parse(fs.readFileSync(LF, 'utf8')); } catch { items = []; }
  for (const x of items) if (['making', 'waiting'].includes(x.state)) if (x.from || x.with === 'plan') { x.state = 'waiting'; delete x.doing; } else { x.state = 'failed'; x.why = 'The Studio was closed while this was being made.'; }
}
function save() { fs.writeFileSync(LF + '.tmp', JSON.stringify(items)); fs.renameSync(LF + '.tmp', LF); bus.emit('media'); }
const key = () => { try { return fs.readFileSync(KF, 'utf8').trim(); } catch { return process.env.GEMINI_API_KEY || ''; } };
function setKey(k) {
  k = String(k || '').trim();
  if (!k) return fs.rmSync(KF, { force: true });
  if (!/^[\w.-]{20,200}$/.test(k)) throw new Error('That does not look like a Google key.');
  fs.writeFileSync(KF, k, { mode: 0o600 });
}
const month = () => new Date().toISOString().slice(0, 7);
function spent() { try { return JSON.parse(fs.readFileSync(path.join(DIR, 'money.json'), 'utf8'))[month()] || 0; } catch { return 0; } }
function pay(usd) { const f = path.join(DIR, 'money.json'); let m = {}; try { m = JSON.parse(fs.readFileSync(f, 'utf8')); } catch { /* first time */ } m[month()] = Math.max(0, (m[month()] || 0) + usd); fs.writeFileSync(f, JSON.stringify(m)); }

// ---- Google's door (no waiting limit of its own: a video takes minutes)
function request(method, url, body) {
  return new Promise((ok, no) => {
    const u = new URL(url, API), b = body && Buffer.from(JSON.stringify(body));
    if (u.origin !== API) return no(new Error('That address is not Google\'s.'));                     // the key goes nowhere else
    const r = https.request(u, { method, headers: { 'x-goog-api-key': key(), ...(b ? { 'Content-Type': 'application/json', 'Content-Length': b.length } : {}) } }, (res) => {
      if ([301, 302, 303, 307].includes(res.statusCode)) { res.resume(); return https.get(res.headers.location, (r2) => take(r2)).on('error', no); }
      take(res);
    });
    const take = (res) => { const L = []; res.on('data', (d) => L.push(d)); res.on('error', no); res.on('end', () => {
      const all = Buffer.concat(L);
      if (res.statusCode < 300) return ok(/json/.test(res.headers['content-type'] || '') ? JSON.parse(all) : all);
      let m = all.toString('utf8').slice(0, 600); try { m = JSON.parse(m).error.message; } catch { /* plain words */ }
      no(Object.assign(new Error(res.statusCode === 429 ? 'Google says this key has nothing left for this, or has no billing. ' + m : m), { status: res.statusCode }));
    }); };
    r.setTimeout(20 * 60000, () => r.destroy(new Error('Google took more than 20 minutes.')));
    r.on('error', no); r.end(b);
  });
}
async function modelFor(kind) {                                                    // the names live in Settings or models.json; else Google is asked what there is
  const own = settings().models?.[kind === 'video' ? 'geminiVideo' : 'geminiImage'];
  if (own) return own;
  const L = (await call('GET', '/v1beta/models?pageSize=1000')).models || [], rx = kind === 'video' ? /generat\w* (?:and edit\w* )?videos?|video generation/i : /image generation|generat\w* (?:and edit\w* )?images?/i;
  const m = L.filter((x) => rx.test(`${x.displayName} ${x.description}`) || (kind !== 'video' && /-image$/.test(x.name))).map((x) => x.name.replace('models/', '')).filter((x) => !/preview|exp|lite/.test(x)).sort().pop();
  if (!m) throw new Error(`I could not find Google's ${kind} model by myself. Write its name in Settings.`);
  return m;
}
async function viaKey(x) {
  const body = { model: await modelFor(x.kind), input: [{ type: 'text', text: x.prompt }, ...x.refs.map((f) => ({ type: 'image', mime_type: TYPE[path.extname(f).slice(1)], data: fs.readFileSync(path.join(DIR, f)).toString('base64') }))],
    response_format: x.kind === 'video' ? { type: 'video', aspect_ratio: x.shape === '9:16' ? '9:16' : '16:9', duration: x.seconds + 's', resolution: x.quality } : { type: 'image', aspect_ratio: x.shape } };
  if (x.kind === 'video' && x.refs.length) body.generation_config = { video_config: { task: x.start ? 'image_to_video' : 'reference_to_video' } };
  let r = await call('POST', '/v1beta/interactions', body);
  for (let i = 0; ['in_progress', 'queued'].includes(r.status) && i < 180; i++) { await new Promise((y) => setTimeout(y, 5000)); r = await call('GET', '/v1beta/interactions/' + encodeURIComponent(r.id)); }
  const all = [...(r.steps || []), ...(r.outputs || [])].flatMap((s) => s.content || [s]), c = all.filter((y) => y?.type === x.kind && (y.data || y.uri)).pop();
  if (!c) throw new Error(all.filter((y) => y?.type === 'text').map((y) => y.text).join(' ').slice(0, 600) || (r.steps || []).map((s) => s.error?.message).filter(Boolean).join(' ') || 'Google sent back nothing (' + (r.status || 'no reason given') + ').');
  let data = c.data ? Buffer.from(c.data, 'base64') : null;
  if (!data) {
    const f = c.uri.match(/files\/[\w-]+/)?.[0];
    for (let i = 0; f && i < 60; i++) { const s = await call('GET', '/v1beta/' + f); if (s.state !== 'PROCESSING') break; await new Promise((y) => setTimeout(y, 3000)); }
    data = await call('GET', f ? `/v1beta/${f}:download?alt=media` : c.uri);
  }
  return put(x, data);
}
function kindOf(b) { return b[0] === 0x89 && b[1] === 0x50 ? 'png' : b[0] === 0xff && b[1] === 0xd8 ? 'jpg' : b.slice(8, 12).toString() === 'WEBP' ? 'webp' : b.slice(4, 8).toString() === 'ftyp' ? (b.slice(8, 10).toString() === 'qt' ? 'mov' : 'mp4') : b.readUInt32BE(0) === 0x1a45dfa3 ? 'webm' : null; }
function put(x, data) {
  const k = data?.length > 100 && kindOf(data);
  if (!k) throw new Error('What came back is not a picture or a video.');
  x.file = x.id + '.' + k; fs.writeFileSync(path.join(DIR, x.file), data);
}
async function viaPlan(x) {
  const t0 = Date.now() - 2000, d = path.join(DIR, 'work', x.id);
  fs.mkdirSync(d, { recursive: true });
  x.refs.forEach((f, i) => fs.copyFileSync(path.join(DIR, f), path.join(d, `reference${i + 1}${path.extname(f)}`)));
  try {
    const r = await cli.run({ who: 'gemini', cwd: d, mode: 'edit', minutes: 8, settings: settings(), model: '', prompt: `Make one picture with your built-in picture generator (not with code, not as SVG) and save it in this folder as picture.png.
Shape: ${x.shape}.${x.refs.length ? ` Use ${x.refs.map((f, i) => `reference${i + 1}${path.extname(f)}`).join(' and ')} in this folder as the picture to start from or to match.` : ''}
Only this one picture, no variants. If you can't copy it here, answer with its full path.

THE PICTURE:
${x.prompt}` });
    const home = path.join(os.homedir(), '.gemini'), seen = [];
    const walk = (p, deep) => { try { for (const e of fs.readdirSync(p, { withFileTypes: true })) { const f = path.join(p, e.name); if (e.isDirectory() && deep) walk(f, deep - 1); else if (e.isFile() && /\.(png|jpe?g|webp)$/i.test(e.name) && !e.name.startsWith('reference')) { const m = fs.statSync(f).mtimeMs; if (m > t0) seen.push({ f, m, here: p.startsWith(d) }); } } } catch { /* no such place */ } };
    walk(d, 2);
    if (!seen.length && r.session && /^[\w-]+$/.test(r.session)) for (const a of fs.existsSync(home) ? fs.readdirSync(home) : []) walk(path.join(home, a, 'brain', r.session), 3);   // where it keeps what it made in this very conversation
    for (const m of r.text.matchAll(/(?:[A-Za-z]:\\|\/)[^\s"'`<>|()]+\.(?:png|jpe?g|webp)/gi)) { const f = path.resolve(m[0]); if ((f.startsWith(home + path.sep) || f.startsWith(d + path.sep)) && fs.existsSync(f) && fs.statSync(f).mtimeMs > t0) seen.push({ f, m: fs.statSync(f).mtimeMs }); }
    const got = seen.sort((a, b) => !!b.here - !!a.here || b.m - a.m)[0];
    if (!got) throw new Error('Gemini made no picture. It said: ' + r.text.slice(0, 400));
    put(x, fs.readFileSync(got.f));
  } finally { fs.rmSync(d, { recursive: true, force: true }); }
}

const priceOf = (x) => x.kind === 'video' ? +((SECOND[x.quality] || 0.07) * x.seconds).toFixed(2) : PICTURE;
async function make(x) {
  const how = settings().pictures || 'plan';                                         // plan | key | both (the plan first, then the key)
  const paid = async () => {
    if (!key()) throw new Error(x.kind === 'video' ? 'Videos need your Google key (Settings), or make it on the Flow page with your plan: "Use Flow".' : 'There is no Google key in Settings.');
    const usd = priceOf(x), cap = +settings().moneyCap || 0;
    if (spent() + usd > cap) throw new Error(`This would cost about $${usd.toFixed(2)}, and your limit of $${cap} for this month would be passed ($${spent().toFixed(2)} used). You can raise it in Settings.`);
    pay(usd);                                                                         // counted before, given back if it fails: two at once can't slip past the limit
    try { await viaKey(x); } catch (e) { pay(-usd); throw e; }
    x.usd = usd; x.by = 'key';
  };
  if (x.kind === 'video' && x.with === 'plan') { put(x, await flow.film(x, { refs: x.refs.map((f) => path.join(DIR, f)), settings: settings(), brain, quick: !!brain, stopped: () => stop, hold: (c) => { filming = c; }, say: (t) => { x.doing = t.slice(0, 90); bus.emit('media'); } })); x.by = 'plan'; return; }
  if (x.kind === 'video' || how === 'key') return paid();
  try { await viaPlan(x); x.by = 'plan'; } catch (e) { if (how !== 'both' || !key()) throw e; await paid(); }
}
// clips on the plan have a line of their own: one window, one clip at a time. A used-up plan is waited out; a sign-in waits for you.
async function filmTurn() {
  if (filming || needs) return;
  const x = items.filter((y) => y.state === 'waiting' && y.with === 'plan' && !(y.notBefore > Date.now())).sort((a, b) => a.at - b.at)[0];
  if (!x) return;
  filming = true; stop = false; x.state = 'making'; x.began = Date.now(); delete x.why; delete x.notBefore; save();
  try { await make(x); x.state = 'ready'; } catch (e) {
    x.why = e.message;
    if (stop) { x.state = 'failed'; x.why = 'You stopped it.'; }
    else if (e.kind === 'signin') { needs = e.message; x.state = 'waiting'; }
    else if (e.kind === 'limit') { x.state = 'waiting'; const t = Date.now() + 3600000; for (const y of items) if (y.state === 'waiting' && y.with === 'plan') { y.notBefore = t; y.why = 'Your plan has no videos left for now. I try again every hour.'; } }
    else if (e.kind !== 'stopped' && e.kind !== 'spent' && !x.tries) { x.tries = 1; x.state = 'waiting'; } else x.state = 'failed';
  }
  filming = null; delete x.doing; x.took = Math.round((Date.now() - x.began) / 1000); save(); filmTurn();
}
setTimeout(() => { if (DIR) filmTurn(); }, 3000).unref(); setInterval(() => { if (DIR) filmTurn(); }, 60000).unref();
const signedIn = () => { needs = ''; save(); filmTurn(); };
const signIn = () => flow.signIn(settings(), signedIn);
/** A clip Claude took back (or changed) leaves the line; one that is being made is left to finish. */
function takeBack(ok) { const n = items.length; items = items.filter((y) => !(y.from && y.state === 'waiting' && !ok(y.from))); if (items.length !== n) save(); }
function stopFilm() { stop = true; if (filming?.pid) cli.kill(filming); }
async function turn() {
  filmTurn();
  if (busy >= 2) return;
  const x = items.filter((y) => y.state === 'waiting' && y.with !== 'plan').sort((a, b) => a.at - b.at)[0];
  if (!x) return;
  busy++; x.state = 'making'; x.began = Date.now(); save(); turn();
  try { await make(x); x.state = 'ready'; } catch (e) { x.state = 'failed'; x.why = e.message; }
  busy--; x.took = Math.round((Date.now() - x.began) / 1000); save(); turn();
}
const own = (f) => /^[\w-]+\.\w+$/.test(f || '') && fs.existsSync(path.join(DIR, f)) ? f : null;
function add(o) {
  const prompt = String(o.prompt || '').trim();
  if (prompt.length < 5) throw new Error('Say what you want to see.');
  const x = { id: crypto.randomBytes(6).toString('hex'), kind: o.kind === 'video' ? 'video' : 'image', title: String(o.title || prompt).slice(0, 80), prompt: prompt.slice(0, 8000), motion: String(o.motion || '').slice(0, 3000), shape: SHAPES.includes(o.shape) ? o.shape : '16:9',
    seconds: Math.min(15, Math.max(3, Math.round(+o.seconds) || 8)), quality: SECOND[o.quality] ? o.quality : '720p', start: !!o.start, ...(o.end ? { end: true } : {}), ...(o.model ? { model: String(o.model).slice(0, 200) } : {}), refs: (o.refs || []).map(own).filter((f) => f && /\.(png|jpe?g|webp)$/.test(f)).slice(0, 5), set: o.set || null, ...(o.kind === 'video' && o.with === 'plan' ? { with: 'plan' } : {}), ...(o.from ? { from: o.from } : {}), ...(o.fix ? { fix: String(o.fix).slice(0, 80) } : {}), state: 'waiting', at: Date.now() };
  const last = x.set ? items.map((y) => y.set).lastIndexOf(x.set) : -1;               // a storyboard reads in order; everything else is newest first
  items.splice(last + 1, 0, x); save(); turn();
  return x;
}
/** One picture for the team, straight into its copy of the project. */
async function forTeam(prompt, shape, to) {
  const x = add({ prompt, shape, title: path.basename(to) });
  while (['waiting', 'making'].includes(x.state)) await new Promise((y) => setTimeout(y, 400));
  if (x.state === 'failed') throw new Error(x.why);
  const f = path.join(DIR, x.file);
  fs.mkdirSync(path.dirname(to), { recursive: true });
  fs.copyFileSync(f, to);
}
const keep = (data, ext) => { const f = 'ref_' + crypto.createHash('sha1').update(data).digest('hex').slice(0, 14) + '.' + ext; fs.writeFileSync(path.join(DIR, f), data); return f; };
function bring(name, data, fix) {                                                        // a file of yours: a reference, or a clip made on the Flow page
  const x = { id: crypto.randomBytes(6).toString('hex'), title: String(name).slice(0, 80), prompt: '', refs: [], state: 'ready', by: 'you', at: Date.now() };
  put(x, data); x.kind = /\.(mp4|mov|webm)$/.test(x.file) ? 'video' : 'image'; x.shape = ''; if (fix) x.fix = String(fix).slice(0, 80);
  items.unshift(x); save(); return x;
}
function drop(id) { const x = items.find((y) => y.id === id); if (!x || x.state === 'making') throw new Error('It is still being made.'); items = items.filter((y) => y !== x); if (x.file) fs.rmSync(path.join(DIR, x.file), { force: true }); save(); }
function toProject(id, folder) {
  const x = items.find((y) => y.id === id);
  if (!x?.file) throw new Error('There is no file yet.');
  const d = path.join(folder, 'made'), stem = x.title.toLowerCase().normalize('NFD').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'made';
  fs.mkdirSync(d, { recursive: true });
  let n = stem + path.extname(x.file), i = 2;
  while (fs.existsSync(path.join(d, n))) n = `${stem}-${i++}${path.extname(x.file)}`;
  fs.copyFileSync(path.join(DIR, x.file), path.join(d, n));
  return { path: 'made/' + n };
}
/** Claude directs: one small call that turns an idea into shots, each with a picture and a movement. */
async function direct(o) {
  const S = settings(), n = Math.min(12, Math.max(1, +o.count || 1));
  const r = await cli.run({ who: 'claude', mode: 'think', lean: true, cwd: path.join(DIR, '..', 'empty'), settings: S, model: S.models?.claudeLight, minutes: 8, prompt: `You are the director. Your partner draws pictures and films clips: it is excellent at that and takes your words literally. Turn this idea into ${n === 1 ? 'one shot' : n + ' shots that tell it in order'}.

THE IDEA, in the person's own words:
${String(o.idea).slice(0, 6000)}

Shape: ${o.shape || '16:9'}. ${o.refs ? 'The person also gives reference pictures: say what must stay the same as in them.' : ''}
Answer with one JSON object and nothing else:
{"shots": [{"title": "2 to 5 words", "picture": "the first frame: who and what, where, the light, the lens and angle, the colours, the mood; 40 to 90 words", "motion": "what moves, what the camera does, what we hear; 20 to 50 words", "seconds": 3 to 15}]}
Describe every person, place and object again in full in each shot, in the same words, so that they look the same: your partner sees one shot at a time. The first shot must stop someone who is scrolling. No text in the pictures unless the idea asks for it. No real people, no brands or characters the person did not name.` });
  const j = cli.json(r.text);
  if (!j?.shots?.length) throw new Error('Claude did not answer in the agreed form. Try again.');
  return { shots: j.shots.slice(0, n).map((s) => ({ title: String(s.title || ''), picture: String(s.picture || ''), motion: String(s.motion || ''), seconds: +s.seconds || 8 })), use: r.usage };
}
const file = (f) => (own(f) ? { path: path.join(DIR, f), type: TYPE[path.extname(f).slice(1)] } : null);
/** A clip Claude asked for in the repository: its pictures come along. */
function fromClaude(job, clip, rev, pics) {
  const refs = pics.map(({ name, data }) => { const f = 'ref_' + crypto.createHash('sha1').update(data).digest('hex').slice(0, 14) + path.extname(name).toLowerCase(); fs.writeFileSync(path.join(DIR, f), data); return f; });
  return add({ kind: 'video', with: 'plan', title: clip.title || clip.id, prompt: clip.prompt, seconds: clip.seconds, shape: clip.shape, start: clip.start, end: clip.end, model: clip.model, refs, set: 'film_' + job, from: { job, clip: clip.id, rev } });
}
const state = () => ({ items: items.slice(0, 200), filming: !!filming, needs, signing: flow.signing(),  key: !!key(), spent: spent(), cap: +settings().moneyCap || 0, prices: { second: SECOND, picture: PICTURE } });

module.exports = { keep, signIn, takeBack, stopFilm, fromClaude, save, all: () => items, busy: () => busy > 0 || !!filming, start, bus, state, setKey, add, bring, drop, toProject, direct, forTeam, file, priceOf, _test: (f, b) => { call = f || call; brain = b; } };
