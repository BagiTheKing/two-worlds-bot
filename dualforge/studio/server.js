'use strict';
// DualForge Studio 3. Runs only on this computer: http://127.0.0.1:4321. No installs, no keys: it uses the `agy` and `claude`
// you are already signed in to, and your own git. On a server of your own (DUALFORGE_SERVER=1, see dualforge/server) the phone is the
// main screen: it may do everything, and the door is open only inside your own Tailscale network.
const http = require('http');
const fs = require('fs');
const os = require('os');
const path = require('path');
const crypto = require('crypto');
const { execFile, execFileSync, spawn } = require('child_process');
// an older Studio that updates itself does not know the files that are new in this one: get them now
for (const f of ['media.js', 'phone.js', 'flow.js', 'fix.js', 'box.js', 'night.js', 'net.js', 'icon.png']) if (!fs.existsSync(path.join(__dirname, f))) {
  try { execFileSync(process.execPath, ['-e', 'fetch(process.argv[1]).then(async (r) => { if (!r.ok) throw new Error(r.status); require("fs").writeFileSync(process.argv[2], Buffer.from(await r.arrayBuffer())); }).catch((e) => { console.error(String(e)); process.exit(1); })', 'https://raw.githubusercontent.com/BagiTheKing/two-worlds-bot/claude/elegant-archimedes-wszq7r/dualforge/studio/' + f, path.join(__dirname, f)], { timeout: 60000, stdio: ['ignore', 'ignore', 'inherit'] }); }
  catch { console.log(`The new file ${f} could not be fetched. Check the internet and start again, or use the newest zip.`); if (f.endsWith('.js')) process.exit(1); }
}
const cli = require('./cli');
const team = require('./team');
const cloud = require('./cloud');
const media = require('./media');
const phone = require('./phone');
const fix = require('./fix');
const box = require('./box');
const night = require('./night');

const SERVER = process.env.DUALFORGE_SERVER === '1';
const VERSION = '6.0', HERE = __dirname, DATA = process.env.DUALFORGE_DATA || path.join(HERE, 'data');
const PORT = +process.env.DUALFORGE_PORT || 4321, KEY = crypto.randomBytes(18).toString('base64url');
const OWN = ['server.js', 'cli.js', 'team.js', 'cloud.js', 'media.js', 'flow.js', 'fix.js', 'phone.js', 'box.js', 'night.js', 'net.js', 'ctl.js', 'icon.png', 'inter.woff2', 'inter-license.txt', 'index.html', 'presets.json', 'READ ME FIRST.txt', 'Start_DualForge.bat'];
fs.mkdirSync(DATA, { recursive: true });

const readJson = (f, d) => { try { return JSON.parse(fs.readFileSync(f, 'utf8').replace(/^\uFEFF/, '')); } catch { return d; } };
function writeJson(f, v) { fs.writeFileSync(f + '.tmp', JSON.stringify(v, null, 1)); fs.renameSync(f + '.tmp', f); }
const SF = path.join(DATA, 'settings.json');
const list = readJson(path.join(HERE, 'models.json'), {});                         // (names of models live only here, on your computer)
let S = { repo: 'BagiTheKing/two-worlds-bot', toolsBranch: 'claude/elegant-archimedes-wszq7r', level: 'balanced', folder: '', folders: [], check: '', minutes: 30, handsFree: true, autoPush: false, pictures: 'plan', filmForClaude: false, teamPictures: true, moneyCap: 5, phone: false, projects: [], home: path.join(os.homedir(), 'DualForge Projects'), claudeCap: 0, claudeEffort: '', geminiEffort: '', geminiFixEffort: 'high', claudePath: '', geminiPath: '', ...readJson(SF, {}) };
S.models = { claudeBig: '', claudeLight: '', geminiRead: '', geminiBuild: '', geminiImage: '', geminiVideo: '', geminiFix: '', ...list.start, ...S.models };
for (const k of Object.keys(S.models)) if (/^gemini(Read|Build|Fix)$/.test(k)) S.models[k] = cli.modelName(S.models[k]);     // (a choice made when the list still showed ID and name together)
if (SERVER) S.phone = true;
const getS = () => S;
team.start(DATA, getS);
cloud.start(DATA, getS);
media.start(DATA, getS);
fix.start(DATA, getS);
if (!list.claude) cli.info('claude', S).then((I) => {                       // no list of names here: `claude --help` says its own, strongest first
  list.claude = [...(/--model <model>([\s\S]*?)\n\s+-/.exec(I.help)?.[1] || '').matchAll(/'([a-z]{3,20})'/g)].map((m) => m[1]);
  if (SERVER && list.claude.length > 1 && !S.models.claudeLight && !S.models.claudeBig) { S.models.claudeBig = list.claude[list.claude.length - 2]; S.models.claudeLight = list.claude[list.claude.length - 1]; writeJson(SF, S); }
}).catch(() => {});
phone.start(DATA);

// ---- what Claude asks for in the repository is filmed on your plan and sent back, without you (Settings: filmForClaude)
let filmsNow = { at: 0, trouble: '', jobs: [] }, looking = false;
async function lookForFilms() {
  if (!S.filmForClaude || looking) return;
  looking = true;
  try {
    const J = await cloud.films(VERSION), has = (j, c) => media.all().some((x) => x.from?.job === j && x.from.clip === c.id && x.from.rev === c.rev);
    media.takeBack((f) => J.some((j) => j.name === f.job && j.clips.some((c) => c.id === f.clip && c.rev === f.rev)));
    for (const j of J) for (const c of j.clips) if (!has(j.name, c) && !j.made.some((m) => m.id === c.id && m.rev === c.rev)) media.fromClaude(j.name, c, c.rev, await cloud.filmPictures(c.refs));
    for (const x of media.all().filter((y) => y.from && y.state === 'ready' && !y.sent)) {
      const j = J.find((y) => y.name === x.from.job);
      await cloud.filmBack(x.from.job, j?.title || x.from.job, { ...x.from, took: x.took, model: x.model_used }, fs.readFileSync(media.file(x.file).path), path.extname(x.file).slice(1));
      x.sent = true; media.save();
    }
    for (const x of media.all().filter((y) => y.from && y.state === 'failed' && !y.sent && J.some((j) => j.name === y.from.job))) { await cloud.filmBack(x.from.job, J.find((j) => j.name === x.from.job).title, { ...x.from, model: x.model_used, why: String(x.why || '').replace(/[\w.+-]+@[\w.-]+/g, '(address)').slice(0, 700) }); x.sent = true; media.save(); }   // so Claude knows why, without you
    filmsNow = { at: Date.now(), trouble: '', jobs: J.map((j) => ({ name: j.name, title: j.title, clips: j.clips.length, made: j.clips.filter((c) => media.all().some((x) => x.from?.job === j.name && x.from.clip === c.id && x.from.rev === c.rev && x.state === 'ready') || j.made.some((m) => m.id === c.id && m.rev === c.rev)).length })) };
  } catch (e) { filmsNow = { ...filmsNow, at: Date.now(), trouble: e.message }; }
  looking = false; push('media', {});
}
setInterval(() => { if (Date.now() - filmsNow.at > (media.all().some((x) => x.from && ['ready', 'failed'].includes(x.state) && !x.sent) ? 20000 : 180000)) lookForFilms(); }, 10000).unref();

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
    if (!I.exe) { add(n, false, who === 'gemini' ? 'I can\'t find "agy". ' + (SERVER ? 'Type on the server:  sudo studio signin gemini' : 'Install the Antigravity CLI and sign in once by typing  agy  in a terminal.') : 'I can\'t find "claude". ' + (SERVER ? 'Type on the server:  sudo studio signin claude' : 'Install Claude Code and sign in once by typing  claude  in a terminal.')); continue; }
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

// ---- every repository of yours, linked: a folder on this computer that the team can work in
const originOf = async (d) => { const r = fs.existsSync(d) ? await cli.execP('git', ['-C', d, 'remote', 'get-url', 'origin']) : { code: 1 }; return r.code ? '' : (r.out.trim().replace(/\.git$/, '').match(/([\w.-]+\/[\w.-]+)$/) || [])[1]?.toLowerCase() || ''; };
async function repos() {
  const owner = S.repo.split('/')[0], seen = new Map(S.projects.map((p) => [p.repo.toLowerCase(), { ...p, linked: fs.existsSync(p.folder) }]));
  let trouble = '';
  try {
    const r = await fetch(`https://api.github.com/users/${encodeURIComponent(owner)}/repos?per_page=100&sort=pushed`, { headers: { 'User-Agent': 'dualforge-studio' }, signal: AbortSignal.timeout(20000) });
    if (!r.ok) throw new Error('GitHub answered ' + r.status);
    for (const x of await r.json()) seen.set(x.full_name.toLowerCase(), { repo: x.full_name, about: x.description || '', ...seen.get(x.full_name.toLowerCase()) });
  } catch (e) { trouble = 'I could not read the list from GitHub just now (' + e.message + ').'; }
  return { owner, problem: trouble, repos: [...seen.values()] };
}
async function link(repo) {
  if (!/^[\w.-]+\/[\w.-]+$/.test(repo || '') || /(^|\/)\.{1,2}(\/|$)/.test(repo)) throw new Error('Write it as owner/name, such as ' + S.repo);
  const name = repo.split('/')[1];
  let folder = '';
  for (const d of [...S.folders, path.join(S.home, name)]) if ((await originOf(d)) === repo.toLowerCase()) { folder = d; break; }
  if (!folder) {
    folder = path.join(S.home, name);
    if (fs.existsSync(folder) && fs.readdirSync(folder).length) throw new Error(`There is already something else in ${folder}. Move it away first.`);
    fs.mkdirSync(S.home, { recursive: true });
    const r = await cli.execP('git', [...(cli.WIN ? ['-c', 'core.longpaths=true'] : []), 'clone', '-q', '--filter=blob:none', `https://github.com/${repo}.git`, folder], { timeout: 45 * 60000, env: { ...process.env, GIT_TERMINAL_PROMPT: '0' } });
    if (r.code) throw new Error(/could not read username|authentication|403|not found/i.test(r.err) ? `GitHub did not let me in to ${repo}. If it is private, ${SERVER ? 'type  sudo studio signin github  on the server' : 'sign in once with GitHub Desktop (desktop.github.com)'}, then link it again.` : r.err.trim().slice(-300));
  }
  S.projects = [...S.projects.filter((p) => p.repo.toLowerCase() !== repo.toLowerCase()), { repo, folder }];
  S.folders = [folder, ...S.folders.filter((x) => x !== folder)].slice(0, 30);
  S.folder ||= folder;
  writeJson(SF, S);
  return { folder, settings: S };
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
media.bus.on('media', () => push('media', {}));
let told = 0; fix.bus.on('fix', () => { if (told) return; told = setTimeout(() => { told = 0; push('fix', {}); }, 300); });
team.bus.on('live', (d) => push('live', d));
setInterval(() => { for (const r of ears) r.write(': \n\n'); }, 25000).unref();

const brief = (j) => ({ id: j.id, goal: j.goal, state: j.state, why: j.why, level: j.level, made: j.made, folder: j.folder, use: j.use });
const TOTALS = () => [...team.jobs.values()].reduce((t, j) => { for (const w of ['claude', 'gemini']) for (const k of ['calls', 'read', 'wrote', 'usd']) t[w][k] += j.use[w][k]; return t; }, { claude: { calls: 0, read: 0, wrote: 0, usd: 0 }, gemini: { calls: 0, read: 0, wrote: 0, usd: 0 } });
// ---- the night work: the fixes go on at GitHub, and a page there for the phone and any computer
const NF = path.join(DATA, 'night.json'), nightNow = () => readJson(NF, {});
function nightSave(v) { fs.writeFileSync(NF, JSON.stringify(v), { mode: 0o600 }); }
const NIGHT = {
  look: async () => { const n = nightNow(), [owner, name] = S.repo.split('/'), link = n.ready && n.repo === S.repo ? `${n.page}#k=${n.key}` : ''; return { ready: !!link, link, qr: link ? phone.qr(link) : null, make: 'https://github.com/settings/personal-access-tokens/new?' + new URLSearchParams({ name: 'DualForge ' + name, description: 'The night work and the page of DualForge Studio', target_name: owner, expires_in: '365', contents: 'write', workflows: 'write' }) }; },
  set: async (d) => {
    const n = nightNow(), first = !(n.ready && n.repo === S.repo), key = n.key || box.newKey(); nightSave({ ...n, key });
    if (!first && !d.github && !d.claude) throw new Error('Paste at least one new line.');
    const page = await night.setUp({ key, github: String(d.github || ''), claude: String(d.claude || ''), repo: S.repo, here: HERE, first }); nightSave({ key, page: page.replace(/\/*$/, '/'), repo: S.repo, ready: true });
  },
  window: async () => {
    const exe = (await cli.info('claude', S))?.exe; if (!exe) throw new Error('I can\'t find Claude on this computer.');
    if (process.platform !== 'win32') throw new Error('Open a terminal and type:  claude setup-token');
    spawn(process.env.ComSpec || 'cmd.exe', ['/d', '/s', '/c', `"start "Claude" cmd /k ""${exe}" setup-token""`], { windowsVerbatimArguments: true, windowsHide: true, stdio: 'ignore', detached: true }).on('error', () => {}).unref();
  },
  go: async () => { const n = nightNow(); if (!n.ready) throw new Error('Set GitHub up first.'); await fix.lend(async (goods, papers) => night.hand(n.key, goods, papers, S, await fix.film(), HERE)); },
  back: async () => { const n = nightNow(), r = await night.back(n.key); await fix.unpack(r.parcel); await r.done(); },
};
const GET = {
  '/api/night': NIGHT.look,
  '/api/start': async () => ({ version: VERSION, server: SERVER, settings: S, lists: { claude: list.claude || [], gemini: list.gemini || [] }, folder: S.folder ? await team.folderInfo(S.folder) : null, presets: readJson(path.join(HERE, 'presets.json'), []) }),
  '/api/jobs': async () => ({ jobs: [...team.jobs.values()].sort((a, b) => b.made - a.made).map(brief), total: TOTALS() }),
  '/api/job': async (q) => { const j = team.jobs.get(q.get('id')); if (!j) throw new Error('No such job.'); return { ...j, diff: ['ready', 'paused', 'failed', 'accepted', 'undone'].includes(j.state) ? await team.diff(j.id) : '' }; },
  '/api/chats': async () => chats.map(({ id, title, at }) => ({ id, title, at })),
  '/api/chat': async (q) => chats.find((c) => c.id === q.get('id')) || { msgs: [] },
  '/api/repos': repos,
  '/api/models': async () => cli.models(S),
  '/api/media': async () => ({ ...media.state(), films: { on: S.filmForClaude, ...filmsNow } }),
  '/api/fix': async () => ({ ...fix.state(), clips: media.all().filter((x) => x.fix), needs: media.state().needs, signing: media.state().signing }),
  '/api/fix/film': async () => fix.film(),
  '/api/fix/video': async (q) => { const b = q.get('b') || '', f = q.get('f') || 'episode.mp4', at = q.get('at') || undefined, p = await cloud.video(b, f, at); return { url: '/film/' + path.basename(p) }; },
  '/api/fix/timeline': async (q) => { const t = await cloud.timeline(q.get('b') || ''); return { beats: t.beats || {}, lines: (t.lines || []).map(({ who, text, start, end }) => ({ who, text, start, end })) }; },
  '/api/phone': async () => ({ on: !!phoneServer, port: PORT + 1, addresses: doors(), phones: phone.list() }),
  '/api/quota': async () => ({ text: await cli.quota(S) }),
  '/api/lessons': async () => ({ list: S.folder && fs.existsSync(S.folder) ? team.lessons((await team.folderInfo(S.folder)).root || S.folder).list : [] }),
  '/api/cloud': async () => cloud.state(),
  '/api/cloud/job': async (q) => cloud.read(q.get('name') || '')
};
const POST = {
  '/api/night/set': NIGHT.set, '/api/night/window': NIGHT.window, '/api/night/go': NIGHT.go, '/api/night/back': NIGHT.back,
  '/api/settings': async (d) => { for (const k of Object.keys(d)) if (k in S) S[k] = k === 'models' ? { ...S.models, ...d.models } : d[k]; if (d.folder) S.folders = [d.folder, ...S.folders.filter((x) => x !== d.folder)].slice(0, 30); writeJson(SF, S); return { settings: S, folder: S.folder ? await team.folderInfo(S.folder) : null }; },
  '/api/repo/link': async (d) => link(d.repo),
  '/api/repo/unlink': async (d) => { S.projects = S.projects.filter((p) => p.repo !== d.repo); writeJson(SF, S); return { settings: S }; },
  '/api/repo/newest': async (d) => { const p = S.projects.find((x) => x.repo === d.repo); if (!p) throw new Error('Link it first.'); const r = await cli.execP('git', ['-C', p.folder, 'pull', '-q', '--ff-only'], { timeout: 20 * 60000, env: { ...process.env, GIT_TERMINAL_PROMPT: '0' } }); if (r.code) throw new Error(r.err.trim().slice(-300)); },
  '/api/pick': async () => ({ folder: await pick() }),
  '/api/history': async () => team.keepHistory(S.folder),
  '/api/job/new': async (d) => { const goals = d.many ? String(d.goal).split(/\n\s*---+\s*\n/).map((x) => x.trim()).filter(Boolean) : [d.goal]; const roots = []; for (const f of d.folders?.length ? d.folders : [d.folder || S.folder]) { const F = await team.folderInfo(f); if (!F.ok) throw new Error((d.folders?.length > 1 ? f + ': ' : '') + F.why); roots.push(F.root); } return { ids: roots.flatMap((folder) => goals.map((goal) => team.create({ ...d, goal, folder }).id)) }; },
  '/api/job/stop': async (d) => team.stop(d.id), '/api/job/again': async (d) => team.again(d.id, d.note), '/api/job/accept': async (d) => team.accept(d.id), '/api/job/undo': async (d) => team.undo(d.id), '/api/job/push': async (d) => team.push(d.id), '/api/job/drop': async (d) => team.drop(d.id), '/api/job/forget': async (d) => team.forget(d.id),
  '/api/chat/send': async (d) => { if (!String(d.text || '').trim()) throw new Error('Write something first.'); const id = d.id || crypto.randomUUID(); talk(id, ['gemini', 'claude'].includes(d.who) ? d.who : 'both', String(d.text), d.mode).catch((e) => push('trouble', { text: e.message })); return { id }; },
  '/api/chat/stop': async (d) => { for (const w of ['gemini', 'claude']) cli.kill(running.get(d.id + w)); },
  '/api/chat/forget': async (d) => { chats = chats.filter((c) => c.id !== d.id); writeJson(CF, chats); },
  '/api/media/make': async (d) => media.add(d), '/api/media/direct': async (d) => { if (String(d.idea || '').trim().length < 5) throw new Error('Write your idea first.'); return media.direct(d); },
  '/api/media/drop': async (d) => media.drop(d.id), '/api/media/project': async (d) => { const f = d.folder || S.folder; if (!f || !fs.existsSync(f)) throw new Error('Choose a project first.'); return media.toProject(d.id, f); },
  '/api/film/signin': async () => media.signIn(), '/api/film/stop': async () => media.stopFilm(), '/api/film/claude': async (d) => { S.filmForClaude = !!d.on; writeJson(SF, S); filmsNow.at = 0; if (d.on) { cloud.forget(); lookForFilms(); } },
  '/api/fix/mark': async (d) => fix.mark(d), '/api/fix/again': async (d) => { fix.again(d); }, '/api/fix/choose': async (d) => { fix.choose(d); }, '/api/fix/decide': async (d) => { await fix.decide(d); }, '/api/fix/pause': async (d) => { await fix.pause(!!d.on); }, '/api/fix/bundle': async (d) => fix.bundle(d),
  '/api/fix/moveout': async () => fix.moveOut(), '/api/fix/stay': async () => { fix.stayHere(); },
  '/api/fix/movein': async (d) => { const r = await fix.moveIn(d.code); if (r.writer) { S.models = { ...S.models, geminiFix: r.writer }; if (r.effort) S.geminiFixEffort = r.effort; writeJson(SF, S); } return { count: r.count }; },
  '/api/key': async (d) => { media.setKey(d.key); return media.state(); },
  '/api/phone/on': async (d) => { if (SERVER && !d.on) throw new Error('On your server the phone is the only way in, so this door stays open. Unlink a phone instead.'); S.phone = !!d.on; writeJson(SF, S); await phoneDoor(); },
  '/api/phone/code': async () => { await phoneDoor(); const ips = doors(); if (!ips.length) throw new Error(SERVER ? 'Tailscale is not connected on the server. Type there:  sudo studio signin tailscale' : 'This computer is not on a network right now.'); const c = phone.newCode(); return { code: c, doors: ips.map((x) => { const at = `http://${x.ip}:${PORT + 1}`; return { at, away: x.away, qr: phone.qr(at + '/pair?c=' + c) }; }) }; },
  '/api/phone/forget': async (d) => phone.forget(d.id),
  '/api/debate': async (d) => { if (!String(d.question || '').trim()) throw new Error('Write the question first.'); const steps = []; const r = await team.debate({ question: d.question, folder: d.useFolder ? S.folder : '', deep: d.deep }, (x) => { const i = steps.findIndex((s) => s.who === x.who && s.label === x.label); if (i < 0) steps.push(x); else steps[i] = x; push('debate', { tag: d.tag, steps }); }); return { ...r, steps }; },
  '/api/test': test,
  '/api/lessons': async (d) => { const F = await team.folderInfo(S.folder); const l = team.lessons(F.root || S.folder); writeJson(l.f, (d.list || []).map(String).filter(Boolean).slice(0, 20)); },
  '/api/cloud/send': async (d) => cloud.send(d.name, d.job), '/api/cloud/accept': async (d) => cloud.accept(d.branch, d.into), '/api/cloud/refresh': async () => { cloud.forget(); return cloud.state(); },
  '/api/update': async () => { const r = await cloud.update(HERE, OWN); if (SERVER && r.changed.length) restartWhenQuiet(); return r; }
};

const TYPES = { '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp' };
function give(res, code, body, type = 'application/json; charset=utf-8') {
  const b = Buffer.isBuffer(body) ? body : Buffer.from(typeof body === 'string' ? body : JSON.stringify(body ?? {}));
  res.writeHead(code, { 'Content-Type': type, 'Content-Length': b.length, 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', 'X-Frame-Options': 'DENY', 'Referrer-Policy': 'no-referrer' });
  res.end(b);
}
// what a phone may not do: anything that runs a program it names, moves money, or changes who may come in
const NOT_BY_PHONE = new Set(['/api/night', '/api/night/set', '/api/night/window', '/api/night/go', '/api/night/back', '/api/film/signin', '/api/film/claude', '/api/pick', '/api/update', '/api/key', '/api/history', '/api/repo/link', '/api/repo/unlink', '/api/phone', '/api/phone/on', '/api/phone/code', '/api/phone/forget']);
function phoneRule(p, d) {
  if (SERVER) { if (p === '/api/pick') throw new Error('Link the repository under Projects, or write the folder.'); return; }     // your own server: the linked phone is its owner
  if (NOT_BY_PHONE.has(p)) throw new Error('This can only be done on the computer.');
  if (p === '/api/settings') for (const k of Object.keys(d)) if (!(k === 'handsFree' || (k === 'folder' && S.folders.includes(d[k])))) throw new Error('This setting can only be changed on the computer.');
  if (p === '/api/job/new') { if (d.check && d.check !== S.check) throw new Error('A test command can only be written on the computer.'); for (const f of [...(d.folders || []), d.folder].filter(Boolean)) if (!S.folders.includes(f)) throw new Error('That folder has to be chosen on the computer first.'); }
  if (p === '/api/media/project' && d.folder && !S.folders.includes(d.folder)) throw new Error('That folder has to be chosen on the computer first.');
}
// While there is work the computer does not fall asleep (its screen may); as soon as there is none, or the Studio closes, it may again.
let awake = null;
function keepAwake() {
  const work = !SERVER && (running.size > 0 || fix.working() || media.busy() || [...team.jobs.values()].some((j) => j.state === 'working' || j.state === 'queued'));
  if (!work && awake) { awake.kill(); awake = null; }
  if (!work || awake) return;
  const ps = "Add-Type -Namespace W -Name P -MemberDefinition '[DllImport(\"kernel32.dll\")] public static extern uint SetThreadExecutionState(uint f);'; [void][W.P]::SetThreadExecutionState(2147483649); [void][Console]::In.ReadLine()";
  const c = process.platform === 'win32' ? ['powershell.exe', ['-NoProfile', '-EncodedCommand', Buffer.from(ps, 'utf16le').toString('base64')]] : process.platform === 'darwin' ? ['caffeinate', ['-i', '-w', String(process.pid)]] : null;
  if (!c) return;
  try { const p = require('child_process').spawn(c[0], c[1], { stdio: ['pipe', 'ignore', 'ignore'], windowsHide: true }); awake = p; p.stdin.on('error', () => {}); p.on('error', () => {}); p.on('close', () => { if (awake === p) awake = null; }); p.unref(); } catch { /* then it sleeps as set */ }
}
setInterval(keepAwake, 30000).unref();
const doors = () => phone.address().filter((x) => !SERVER || x.away);                 // a server is on the open internet: only Tailscale's address, never the public one
let phoneServer = null, quiet = null;
function restartWhenQuiet() {                                                        // the service starts it again; work that is going on is finished first
  quiet ||= setInterval(() => { if (!running.size && ![...team.jobs.values()].some((j) => j.state === 'working' || j.state === 'queued') && !media.busy() && !fix.busy()) process.exit(0); }, 3000);
}
async function phoneDoor() {
  if (S.phone && !phoneServer) await new Promise((ok, no) => { const s = http.createServer((a, b) => serve(a, b, true)); s.on('error', (e) => no(new Error('The door for the phone did not open: ' + e.message))); const at = SERVER ? doors()[0]?.ip : '0.0.0.0'; if (!at) return no(new Error('Waiting for Tailscale.')); s.listen(PORT + 1, at, () => { phoneServer = s; phoneServer.at = at; ok(); }); });
  if (!S.phone && phoneServer) { phoneServer.closeAllConnections?.(); await new Promise((y) => phoneServer.close(y)); phoneServer = null; }
}
function sendFile(req, res, f) {                                                     // in parts, because phones only play videos that way
  const size = fs.statSync(f.path).size, m = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range || '');
  let a = 0, z = size - 1;
  if (m && (m[1] || m[2])) { a = m[1] ? +m[1] : Math.max(0, size - +m[2]); z = m[1] && m[2] ? Math.min(+m[2], z) : z; if (a > z) { res.writeHead(416, { 'Content-Range': 'bytes */' + size }); return res.end(); } }
  res.writeHead(m ? 206 : 200, { 'Content-Type': f.type, 'Content-Length': z - a + 1, 'Accept-Ranges': 'bytes', 'Cache-Control': 'private, max-age=86400', 'X-Content-Type-Options': 'nosniff', ...(m ? { 'Content-Range': `bytes ${a}-${z}/${size}` } : {}) });
  fs.createReadStream(f.path, { start: a, end: z }).on('error', () => res.destroy()).pipe(res);
}
async function bodyOf(req, max) { const L = []; let n = 0; for await (const c of req) { n += c.length; if (n > max) throw new Error('That is too big.'); L.push(c); } return Buffer.concat(L); }

const serve = async (req, res, byPhone) => {
  const u = new URL(req.url, 'http://127.0.0.1'), host = (req.headers.host || '').replace(/:\d+$/, '');
  if (!byPhone && !['127.0.0.1', 'localhost'].includes(host)) return give(res, 403, 'no', 'text/plain');
  if (u.pathname === '/manifest.json') return give(res, 200, { name: 'DualForge Studio', short_name: 'DualForge', start_url: '/', display: 'standalone', background_color: '#0b0e14', theme_color: '#0b0e14', icons: [{ src: '/icon.png', sizes: '512x512', type: 'image/png' }] });
  if (u.pathname === '/inter.woff2') return give(res, 200, fs.existsSync(path.join(HERE, 'inter.woff2')) ? fs.readFileSync(path.join(HERE, 'inter.woff2')) : '', 'font/woff2');
  if (u.pathname === '/icon.png') return give(res, 200, fs.readFileSync(path.join(HERE, 'icon.png')), 'image/png');
  if (byPhone) {
    if (u.pathname === '/pair') {
      try {
        const c = req.method === 'POST' ? new URLSearchParams((await bodyOf(req, 2000)).toString()).get('code') : u.searchParams.get('c');
        const t = phone.pair(c || '', req.headers['user-agent']); push('phone', {});
        res.writeHead(303, { Location: '/', 'Set-Cookie': `studio=${t}; HttpOnly; SameSite=Strict; Path=/; Max-Age=31536000` }); return res.end();
      } catch (e) { return give(res, 403, phone.PAIR(e.message, SERVER), 'text/html; charset=utf-8'); }
    }
    if (!phone.known(req.headers.cookie)) return u.pathname === '/' ? give(res, 200, phone.PAIR('', SERVER), 'text/html; charset=utf-8') : give(res, 403, { trouble: 'This phone is not linked any more. Reload the page.' });
  }
  if (req.method === 'GET' && u.pathname === '/') return give(res, 200, fs.readFileSync(path.join(HERE, 'index.html'), 'utf8').replace('%KEY%', KEY).replace('%PHONE%', byPhone ? '1' : '').replaceAll('%SERVER%', SERVER ? '1' : ''), 'text/html; charset=utf-8');
  if ((req.headers['x-studio'] || u.searchParams.get('k')) !== KEY) return give(res, 403, { trouble: 'Reload this page: the Studio was started again.' });   // only this page may give orders
  try {
    if (req.method === 'GET' && u.pathname === '/api/events') { res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-store' }); res.write(': hello\n\n'); ears.add(res); req.on('close', () => ears.delete(res)); return; }
    if (req.method === 'GET' && u.pathname === '/picture') { const p = u.searchParams.get('path') || '', t = TYPES[path.extname(p).toLowerCase()], b = t && await cloud.picture(u.searchParams.get('job') || '', p); return b?.length ? give(res, 200, b, t) : give(res, 404, 'no', 'text/plain'); }
    if (req.method === 'GET' && u.pathname.startsWith('/made/')) { const f = media.file(u.pathname.slice(6)); return f ? sendFile(req, res, f) : give(res, 404, 'no', 'text/plain'); }
    if (req.method === 'GET' && u.pathname.startsWith('/film/')) { const n = u.pathname.slice(6), p = path.join(DATA, 'films', n); return /^[0-9a-f]{16}-(episode|moment)\.mp4$/.test(n) && fs.existsSync(p) ? sendFile(req, res, { path: p, type: 'video/mp4' }) : give(res, 404, 'no', 'text/plain'); }
    if (req.method === 'GET' && u.pathname.startsWith('/fixed/')) { const [, , id, n] = u.pathname.split('/'), f = fix.file(id, n); return f ? sendFile(req, res, f) : give(res, 404, 'no', 'text/plain'); }
    if (req.method === 'POST' && u.pathname === '/api/media/bring') return give(res, 200, media.bring(u.searchParams.get('name') || 'file', await bodyOf(req, 300e6), u.searchParams.get('fix')));
    const f = (req.method === 'POST' ? POST : GET)[u.pathname];
    if (!f) return give(res, 404, { trouble: 'Not found.' });
    let d = u.searchParams;
    if (req.method === 'POST') d = JSON.parse((await bodyOf(req, 4e6)).toString('utf8') || '{}');
    if (byPhone) phoneRule(u.pathname, req.method === 'POST' ? d : {});
    else if (u.pathname === '/api/job/new' && d.check !== undefined) { S.check = String(d.check); writeJson(SF, S); }
    give(res, 200, await f(d));
  } catch (e) { if (!res.headersSent) give(res, 400, { trouble: e.message }); }
};
const server = http.createServer((a, b) => serve(a, b, false));
server.on('error', (e) => { console.log(e.code === 'EADDRINUSE' ? `The Studio is already open: http://127.0.0.1:${PORT}\nIf the old version is still running, close its window first.` : e.message); process.exit(1); });
server.listen(PORT, '127.0.0.1', () => {
  const url = `http://127.0.0.1:${PORT}/`;
  console.log(`DualForge Studio ${VERSION} is open at ${url}` + (SERVER ? '' : '\nKeep this window open while you use it. Close it to stop.'));
  phoneDoor().catch((e) => console.log(e.message));
  if (SERVER) setInterval(() => {                                                    // Tailscale may come up later than the Studio, or get another address
    const ip = doors()[0]?.ip; if (phoneServer && ip && phoneServer.at !== ip) { phoneServer.closeAllConnections?.(); phoneServer.close(); phoneServer = null; }
    if (!phoneServer && ip) phoneDoor().catch((e) => console.log(e.message));
  }, 5000);
  if (SERVER || process.argv.includes('--quiet')) return;
  if (process.platform === 'win32') execFile('cmd.exe', ['/c', 'start', '', url], { windowsHide: true }, () => {});
  else spawn(process.platform === 'darwin' ? 'open' : 'xdg-open', [url], { stdio: 'ignore', detached: true }).on('error', () => {}).unref();
});
