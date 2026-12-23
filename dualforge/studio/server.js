'use strict';
// DualForge Studio 3. Runs only on this computer: http://127.0.0.1:4321. No installs, no keys: it uses the `agy` and `claude`
// you are already signed in to, and your own git.
const http = require('http');
const fs = require('fs');
const os = require('os');
const path = require('path');
const crypto = require('crypto');
const { execFile, spawn } = require('child_process');
const cli = require('./cli');
const team = require('./team');
const cloud = require('./cloud');

const VERSION = '3.0', HERE = __dirname, DATA = process.env.DUALFORGE_DATA || path.join(HERE, 'data');
const PORT = +process.env.DUALFORGE_PORT || 4321, KEY = crypto.randomBytes(18).toString('base64url');
const OWN = ['server.js', 'cli.js', 'team.js', 'cloud.js', 'index.html', 'presets.json', 'READ ME FIRST.txt', 'Start_DualForge.bat'];
fs.mkdirSync(DATA, { recursive: true });

const readJson = (f, d) => { try { return JSON.parse(fs.readFileSync(f, 'utf8').replace(/^\uFEFF/, '')); } catch { return d; } };
function writeJson(f, v) { fs.writeFileSync(f + '.tmp', JSON.stringify(v, null, 1)); fs.renameSync(f + '.tmp', f); }
const SF = path.join(DATA, 'settings.json');
const list = readJson(path.join(HERE, 'models.json'), {});                         // (names of models live only here, on your computer)
let S = { repo: 'BagiTheKing/two-worlds-bot', toolsBranch: 'claude/elegant-archimedes-wszq7r', level: 'balanced', folder: '', folders: [], check: '', minutes: 30, claudeCap: 0, claudeEffort: '', geminiEffort: '', claudePath: '', geminiPath: '', ...readJson(SF, {}) };
S.models = { claudeBig: '', claudeLight: '', geminiRead: '', geminiBuild: '', ...list.start, ...S.models };
const getS = () => S;
team.start(DATA, getS);
cloud.start(DATA, getS);

// ---- talking to one of them (or both), in your folder
const CF = path.join(DATA, 'chats.json');
let chats = readJson(CF, []);
const running = new Map();
async function talk(id, who, text, mode) {
  let c = chats.find((x) => x.id === id);
  if (!c) { c = { id, title: text.slice(0, 60), folder: S.folder, at: Date.now(), sessions: {}, msgs: [] }; chats.unshift(c); }
  c.at = Date.now();
  c.msgs.push({ who: 'you', text });
  writeJson(CF, chats); push('chat', { id });
  await Promise.all((who === 'both' ? ['gemini', 'claude'] : [who]).map(async (w) => {
    const seen = c.msgs.map((m) => m.who).lastIndexOf(w);                         // what the others said since this one last spoke
    const other = c.msgs.slice(seen + 1, -1).filter((m) => m.who !== w && !m.bad).map((m) => `${m.who === 'you' ? 'THE PERSON' : m.who.toUpperCase()}: ${m.text.slice(0, 2500)}`).join('\n\n');
    const m = { who: w, text: '', live: true, at: Date.now() };
    c.msgs.push(m); push('chat', { id });
    let last = 0;
    const key = id + w;
    try {
      const r = await cli.run({ who: w, cwd: c.folder && fs.existsSync(c.folder) ? c.folder : os.homedir(), mode: mode === 'edit' && who !== 'both' ? 'edit' : 'read', lean: w === 'claude', keep: true, session: c.sessions[w], model: w === 'claude' ? S.models.claudeBig : S.models.geminiRead, effort: w === 'claude' ? S.claudeEffort : S.geminiEffort, minutes: S.minutes, settings: S,
        prompt: (w === 'claude' && mode === 'edit' && seen < 0 ? 'If this folder has a CLAUDE.md, read it before you change anything, and keep its rules.\n\n' : '') + (other ? `Said in this conversation since your last answer:\n${other}\n\nNOW:\n${text}` : text), hold: (x) => running.set(key, x),
        onDelta: (x) => { m.text += x; if (Date.now() - last > 250) { last = Date.now(); push('chat', { id }); } }, onLog: (x) => { m.doing = String(x).slice(0, 100); push('chat', { id }); } });
      Object.assign(m, { text: r.text, use: r.usage, seconds: r.seconds }); c.sessions[w] = r.session;
    } catch (e) { Object.assign(m, { bad: true, text: (m.text ? m.text + '\n\n' : '') + e.message }); if (/session|conversation/i.test(e.message)) c.sessions[w] = null; }
    delete m.live; delete m.doing; running.delete(key); writeJson(CF, chats); push('chat', { id });
  }));
}

// ---- the self-test: the same road as real work, with a tiny project
async function test() {
  const out = [], add = (name, ok, text) => { out.push({ name, ok, text }); push('test', { out }); };
  const g = await cli.execP('git', ['--version']); add('Git', !g.code, g.code ? 'Not found. Get it from https://git-scm.com/downloads' : g.out.trim());
  for (const who of ['gemini', 'claude']) {
    const n = who === 'gemini' ? 'Gemini' : 'Claude', I = await cli.info(who, S, true);
    if (!I.exe) { add(n, false, who === 'gemini' ? 'I can\'t find "agy". Install the Antigravity CLI and sign in once by typing  agy  in a terminal.' : 'I can\'t find "claude". Install Claude Code and sign in once by typing  claude  in a terminal.'); continue; }
    add(n + ' is installed', true, `${I.version} (${I.exe})`);
    try { const r = await cli.run({ who, prompt: 'Reply with exactly this and nothing else: {"ok": true}', cwd: path.join(DATA, 'empty'), mode: who === 'claude' ? 'think' : 'read', lean: true, model: who === 'claude' ? S.models.claudeLight : S.models.geminiRead, settings: S, minutes: 4 }); add(n + ' answers', !!cli.json(r.text)?.ok, cli.json(r.text)?.ok ? `in ${r.seconds} seconds, ${r.usage.read} tokens read` : 'It said: ' + r.text.slice(0, 300)); } catch (e) { add(n + ' answers', false, e.message.slice(0, 500)); }
  }
  if (!out.some((x) => !x.ok)) {
    const d = path.join(DATA, 'selftest'); fs.rmSync(d, { recursive: true, force: true }); fs.mkdirSync(d);
    fs.writeFileSync(path.join(d, 'hello.txt'), 'hello\n');
    try { const r = await cli.run({ who: 'gemini', prompt: 'In this folder, change the file hello.txt so that its only line is: goodbye\nDo it now, in the file.', cwd: d, mode: 'edit', model: S.models.geminiBuild, settings: S, minutes: 5 }); const t = fs.readFileSync(path.join(d, 'hello.txt'), 'utf8').trim(); add('Gemini can change files', t === 'goodbye', t === 'goodbye' ? 'yes' : 'The file did not change. It said: ' + r.text.slice(0, 400)); } catch (e) { add('Gemini can change files', false, e.message.slice(0, 500)); }
    fs.rmSync(d, { recursive: true, force: true });
  }
  return { out, done: true };
}

function pick() {
  const run = (f, a) => cli.execP(f, a, { timeout: 300000 });
  if (process.platform === 'win32') return run('powershell.exe', ['-NoProfile', '-STA', '-Command', "[Console]::OutputEncoding=[Text.Encoding]::UTF8;Add-Type -AssemblyName System.Windows.Forms;$f=New-Object System.Windows.Forms.FolderBrowserDialog;$f.Description='Pick your project folder';$t=New-Object System.Windows.Forms.Form;$t.TopMost=$true;if($f.ShowDialog($t) -eq 'OK'){[Console]::Write($f.SelectedPath)}"]).then((r) => r.out.trim());
  if (process.platform === 'darwin') return run('osascript', ['-e', 'POSIX path of (choose folder with prompt "Pick your project folder")']).then((r) => r.out.trim());
  return run('zenity', ['--file-selection', '--directory']).then((r) => r.out.trim());
}

// ---- the page and its doors
const ears = new Set();
function push(ev, d) { for (const r of ears) r.write(`event: ${ev}\ndata: ${JSON.stringify(d)}\n\n`); }
team.bus.on('job', (id) => push('job', { id }));
team.bus.on('live', (d) => push('live', d));
setInterval(() => { for (const r of ears) r.write(': \n\n'); }, 25000).unref();

const brief = (j) => ({ id: j.id, goal: j.goal, state: j.state, why: j.why, level: j.level, made: j.made, folder: j.folder, use: j.use });
const TOTALS = () => [...team.jobs.values()].reduce((t, j) => { for (const w of ['claude', 'gemini']) for (const k of ['calls', 'read', 'wrote', 'usd']) t[w][k] += j.use[w][k]; return t; }, { claude: { calls: 0, read: 0, wrote: 0, usd: 0 }, gemini: { calls: 0, read: 0, wrote: 0, usd: 0 } });
const GET = {
  '/api/start': async () => ({ version: VERSION, settings: S, lists: { claude: list.claude || [], gemini: list.gemini || [] }, folder: S.folder ? await team.folderInfo(S.folder) : null, presets: readJson(path.join(HERE, 'presets.json'), []) }),
  '/api/jobs': async () => ({ jobs: [...team.jobs.values()].sort((a, b) => b.made - a.made).map(brief), total: TOTALS() }),
  '/api/job': async (q) => { const j = team.jobs.get(q.get('id')); if (!j) throw new Error('No such job.'); return { ...j, diff: ['ready', 'paused', 'failed'].includes(j.state) ? await team.diff(j.id) : '' }; },
  '/api/chats': async () => chats.map(({ id, title, at }) => ({ id, title, at })),
  '/api/chat': async (q) => chats.find((c) => c.id === q.get('id')) || { msgs: [] },
  '/api/models': async () => cli.models(S),
  '/api/quota': async () => ({ text: await cli.quota(S) }),
  '/api/lessons': async () => ({ list: S.folder && fs.existsSync(S.folder) ? team.lessons((await team.folderInfo(S.folder)).root || S.folder).list : [] }),
  '/api/cloud': async () => cloud.state(),
  '/api/cloud/job': async (q) => cloud.read(q.get('name') || '')
};
const POST = {
  '/api/settings': async (d) => { for (const k of Object.keys(d)) if (k in S) S[k] = k === 'models' ? { ...S.models, ...d.models } : d[k]; if (d.folder) S.folders = [d.folder, ...S.folders.filter((x) => x !== d.folder)].slice(0, 10); writeJson(SF, S); return { settings: S, folder: S.folder ? await team.folderInfo(S.folder) : null }; },
  '/api/pick': async () => ({ folder: await pick() }),
  '/api/history': async () => team.keepHistory(S.folder),
  '/api/job/new': async (d) => { const goals = d.many ? String(d.goal).split(/\n\s*---+\s*\n/).map((x) => x.trim()).filter(Boolean) : [d.goal]; const F = await team.folderInfo(d.folder || S.folder); if (!F.ok) throw new Error(F.why); return { ids: goals.map((goal) => team.create({ ...d, goal, folder: F.root }).id) }; },
  '/api/job/stop': async (d) => team.stop(d.id), '/api/job/again': async (d) => team.again(d.id, d.note), '/api/job/accept': async (d) => team.accept(d.id), '/api/job/push': async (d) => team.push(d.id), '/api/job/drop': async (d) => team.drop(d.id), '/api/job/forget': async (d) => team.forget(d.id),
  '/api/chat/send': async (d) => { if (!String(d.text || '').trim()) throw new Error('Write something first.'); const id = d.id || crypto.randomUUID(); talk(id, ['gemini', 'claude'].includes(d.who) ? d.who : 'both', String(d.text), d.mode).catch((e) => push('trouble', { text: e.message })); return { id }; },
  '/api/chat/stop': async (d) => { for (const w of ['gemini', 'claude']) cli.kill(running.get(d.id + w)); },
  '/api/chat/forget': async (d) => { chats = chats.filter((c) => c.id !== d.id); writeJson(CF, chats); },
  '/api/debate': async (d) => { if (!String(d.question || '').trim()) throw new Error('Write the question first.'); const steps = []; const r = await team.debate({ question: d.question, folder: d.useFolder ? S.folder : '', deep: d.deep }, (x) => { const i = steps.findIndex((s) => s.who === x.who && s.label === x.label); if (i < 0) steps.push(x); else steps[i] = x; push('debate', { tag: d.tag, steps }); }); return { ...r, steps }; },
  '/api/test': test,
  '/api/lessons': async (d) => { const F = await team.folderInfo(S.folder); const l = team.lessons(F.root || S.folder); writeJson(l.f, (d.list || []).map(String).filter(Boolean).slice(0, 20)); },
  '/api/cloud/send': async (d) => cloud.send(d.name, d.job), '/api/cloud/accept': async (d) => cloud.accept(d.branch, d.into), '/api/cloud/refresh': async () => { cloud.forget(); return cloud.state(); },
  '/api/update': async () => cloud.update(HERE, OWN)
};

const TYPES = { '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp' };
function give(res, code, body, type = 'application/json; charset=utf-8') {
  const b = Buffer.isBuffer(body) ? body : Buffer.from(typeof body === 'string' ? body : JSON.stringify(body ?? {}));
  res.writeHead(code, { 'Content-Type': type, 'Content-Length': b.length, 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', 'X-Frame-Options': 'DENY', 'Referrer-Policy': 'no-referrer' });
  res.end(b);
}
const server = http.createServer(async (req, res) => {
  const u = new URL(req.url, 'http://127.0.0.1'), host = (req.headers.host || '').replace(/:\d+$/, '');
  if (!['127.0.0.1', 'localhost'].includes(host)) return give(res, 403, 'no', 'text/plain');
  if (req.method === 'GET' && u.pathname === '/') return give(res, 200, fs.readFileSync(path.join(HERE, 'index.html'), 'utf8').replace('%KEY%', KEY), 'text/html; charset=utf-8');
  if ((req.headers['x-studio'] || u.searchParams.get('k')) !== KEY) return give(res, 403, { trouble: 'Reload this page: the Studio was started again.' });   // only this page may give orders
  try {
    if (req.method === 'GET' && u.pathname === '/api/events') { res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-store' }); res.write(': hello\n\n'); ears.add(res); req.on('close', () => ears.delete(res)); return; }
    if (req.method === 'GET' && u.pathname === '/picture') { const p = u.searchParams.get('path') || '', t = TYPES[path.extname(p).toLowerCase()], b = t && await cloud.picture(u.searchParams.get('job') || '', p); return b?.length ? give(res, 200, b, t) : give(res, 404, 'no', 'text/plain'); }
    const f = (req.method === 'POST' ? POST : GET)[u.pathname];
    if (!f) return give(res, 404, { trouble: 'Not found.' });
    let d = u.searchParams;
    if (req.method === 'POST') { const L = []; let n = 0; for await (const c of req) { n += c.length; if (n > 4e6) throw new Error('That is too long.'); L.push(c); } d = JSON.parse(Buffer.concat(L).toString('utf8') || '{}'); }
    give(res, 200, await f(d));
  } catch (e) { if (!res.headersSent) give(res, 400, { trouble: e.message }); }
});
server.on('error', (e) => { console.log(e.code === 'EADDRINUSE' ? `The Studio is already open: http://127.0.0.1:${PORT}\nIf the old version is still running, close its window first.` : e.message); process.exit(1); });
server.listen(PORT, '127.0.0.1', () => {
  const url = `http://127.0.0.1:${PORT}/`;
  console.log(`DualForge Studio ${VERSION} is open at ${url}\nKeep this window open while you use it. Close it to stop.`);
  if (process.argv.includes('--quiet')) return;
  if (process.platform === 'win32') execFile('cmd.exe', ['/c', 'start', '', url], { windowsHide: true }, () => {});
  else spawn(process.platform === 'darwin' ? 'open' : 'xdg-open', [url], { stdio: 'ignore', detached: true }).on('error', () => {}).unref();
});
