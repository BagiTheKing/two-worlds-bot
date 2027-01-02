'use strict';
// Jobs that run on GitHub (watching videos, comparing versions, polishing shots): sent as a branch studio/<job>, answered on
// preview-dualforge-<job>, Gemini's changes on gemini/<job>. Uses this computer's own git sign-in.
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { spawn } = require('child_process');

const NAME = /^[a-z0-9][a-z0-9._-]{0,50}$/, BRANCH = /^[A-Za-z0-9][A-Za-z0-9._/-]{0,120}$/;
const KINDS = ['ask', 'review', 'compare', 'task', 'build', 'probe'];
const SECRET = /AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[0-9A-Za-z]{30,}|github_pat_\w{30,}|sk-[A-Za-z0-9_-]{30,}/;
let DATA, GIT, settings;

function git(args, { input, env, raw, ok } = {}) {
  return new Promise((yes, no) => {
    const c = spawn('git', ['--git-dir', GIT, ...args], { windowsHide: true, env: { ...process.env, GIT_TERMINAL_PROMPT: '0', ...env } });
    const out = []; let err = '';
    const t = setTimeout(() => c.kill(), 240000);
    c.stdout.on('data', (d) => out.push(d)); c.stderr.on('data', (d) => { err += d; });
    c.stdin.on('error', () => {}); c.stdin.end(input);
    c.on('error', () => { clearTimeout(t); no(new Error('Git is not installed on this computer. Get it from https://git-scm.com/downloads, then start the Studio again.')); });
    c.on('close', (code) => {
      clearTimeout(t);
      if (code && !ok) {
        const m = err.replace(/:\/\/[^@/\s]*@/g, '://');
        if (/could not read username|authentication failed|permission to|403|terminal prompts disabled/i.test(m)) return no(new Error('GitHub does not know you on this computer yet, or this account may not push. Sign in once with GitHub Desktop (desktop.github.com) and try again.'));
        if (/could not resolve host|unable to access/i.test(m)) return no(new Error('I can\'t reach GitHub. Check your internet connection.'));
        return no(new Error(`git ${args[0]}: ${m.trim().slice(-400)}`));
      }
      const b = Buffer.concat(out); yes(raw ? b : b.toString('utf8').trim());
    });
  });
}

const repo = () => settings().repo;
let ready;
function start(dir, getSettings) { DATA = dir; GIT = path.join(dir, 'repo.git'); settings = getSettings; ready = null; }
const gate = {};
const open = () => (gate.open ??= open1().finally(() => { gate.open = null; }));
async function open1() {
  const r = repo();
  if (ready === r) return;
  if (!fs.existsSync(GIT)) await new Promise((y, n) => spawn('git', ['init', '-q', '--bare', GIT], { windowsHide: true }).on('error', n).on('close', y));
  await git(['config', 'remote.origin.url', /:\/\/|^[/\\]|^[A-Za-z]:/.test(r) ? r : `https://github.com/${r}.git`]);
  await git(['config', 'remote.origin.promisor', 'true']);                         // files come only when they are looked at
  await git(['config', 'remote.origin.partialclonefilter', 'blob:none']);
  ready = r;
}
const fetching = new Map();
const fetchB = (b) => { if (!fetching.has(b)) fetching.set(b, fetchB1(b).finally(() => fetching.delete(b))); return fetching.get(b); };      // two asking for the same branch at once would lock each other out
async function fetchB1(b) {
  if (!BRANCH.test(b) || b.includes('..')) throw new Error('That is not a branch name.');
  await git(['fetch', '-q', '--no-tags', '--filter=blob:none', 'origin', `+refs/heads/${b}:refs/studio/${b}`]);
  return git(['rev-parse', `refs/studio/${b}`]);
}
const memos = {};
async function memo(k, sec, make) { const m = memos[k]; if (m && Date.now() - m.t < sec * 1000) return m.v; const v = await make(m?.v); memos[k] = { t: Date.now(), v }; return v; }
const heads = () => memo('heads', 20, async () => { await open(); return Object.fromEntries((await git(['ls-remote', '--heads', 'origin'])).split('\n').filter(Boolean).map((x) => x.split('\trefs/heads/').reverse())); });
const runs = () => memo('runs', 75, async (old) => {
  if (!/^[\w.-]+\/[\w.-]+$/.test(repo())) return {};
  try {
    const L = (await (await fetch(`https://api.github.com/repos/${repo()}/actions/runs?event=push&per_page=60`, { headers: { 'User-Agent': 'dualforge-studio' }, signal: AbortSignal.timeout(20000) })).json()).workflow_runs || [], o = {};
    for (const x of L) if (x.name === 'DualForge' && !o[x.head_branch]) o[x.head_branch] = { status: x.status, result: x.conclusion, url: x.html_url };
    return o;
  } catch { return old || {}; }
});
async function tools() {
  const H = await heads();
  return memo('tools', 600, async () => { if (!H.main) return settings().toolsBranch; await fetchB('main'); return (await git(['ls-tree', '--name-only', 'refs/studio/main', '.github/workflows/dualforge.yml'], { ok: true })) ? 'main' : settings().toolsBranch; });
}
const show = (b, p, raw) => git(['show', `refs/studio/${b}:${p}`], { ok: true, raw });
const parse = (t) => { try { return JSON.parse(t); } catch { return null; } };

async function state() {
  const [H, R] = await Promise.all([heads(), runs()]), J = {};
  for (const b of Object.keys(H)) for (const [pre, k] of [['preview-dualforge-', 'reply'], ['studio/', 'sent'], ['gemini/', 'pushed']]) if (b.startsWith(pre) && !b.startsWith('studio/fix-')) (J[b.slice(pre.length)] ??= {})[k] = b;
  const jobs = Object.entries(J).map(([name, j]) => {
    const r = R['studio/' + name];
    let where = j.reply ? 'answered' : j.pushed ? 'changed' : 'sent';
    if (r && r.status !== 'completed') where = r.status === 'in_progress' ? 'running' : 'waiting'; else if (r && r.result && r.result !== 'success') where = 'failed';
    return { name, ...j, where, run: r };
  }).sort((a, b) => ['answered', 'changed', 'failed'].includes(a.where) - ['answered', 'changed', 'failed'].includes(b.where) || a.name.localeCompare(b.name));
  return { repo: repo(), tools: await tools(), jobs, videos: Object.keys(H).filter((b) => b.startsWith('preview-') && !b.startsWith('preview-dualforge-')).sort(), branches: Object.keys(H).filter((b) => !/^(preview-|studio\/)/.test(b)).sort() };
}
async function bring(b, paths) {
  if (!paths.length) return;
  const ids = [...new Set((await git(['ls-tree', '-r', `refs/studio/${b}`, '--', ...paths])).split('\n').map((x) => x.split(/\s+/)[2]))];
  await git(['-c', 'fetch.negotiationAlgorithm=noop', 'fetch', '-q', '--no-tags', '--no-write-fetch-head', '--filter=blob:none', 'origin', '--stdin'], { input: ids.join('\n') + '\n', ok: true });
}
async function read(name) {
  if (!/^[A-Za-z0-9][A-Za-z0-9._-]{0,60}$/.test(name)) throw new Error('That is not a job name.');
  const H = await heads(), o = { name }, b = 'preview-dualforge-' + name;
  let g = 'gemini/' + name;
  if (H[b]) {
    await fetchB(b); o.branch = b; o.report = await show(b, 'report.md');
    const r = parse(await show(b, 'reply.json'));
    if (r) Object.assign(o, { job: r.job, status: r.status, minutes: r.minutes });
    o.pictures = (await git(['ls-tree', '-r', '--name-only', `refs/studio/${b}`])).split('\n').filter((f) => /\.(jpe?g|png|webp)$/i.test(f)).slice(0, 60);
    bring(b, o.pictures).catch(() => {});
    g = parse(await show(b, 'pushed.json'))?.branch || g;
  }
  if (H[g] && g.startsWith('gemini/')) {
    const sha = await fetchB(g); let base = sha + '^';
    for (const x of (await git(['log', '--first-parent', '-30', '--format=%H %an', sha])).split('\n').slice(1)) { base = x.split(' ')[0]; if (!x.includes('Gemini')) break; }
    o.pushed = g; o.diff = (await git(['diff', base, sha], { ok: true })).slice(0, 300000);
  }
  const s = 'studio/' + name;
  if (!o.job && H[s]) { await fetchB(s); o.job = parse(await show(s, `dualforge/inbox/${name}.json`)); }
  return o;
}
async function commit(parent, files, message, second, tree, alone) {
  const ix = path.join(DATA, 'index_' + crypto.randomBytes(4).toString('hex')), env = { GIT_INDEX_FILE: ix };
  try {
    if (!tree) {
      await git(parent ? ['read-tree', parent] : ['read-tree', '--empty'], { env });
      for (const [p, t] of Object.entries(files)) { if (t === null) { await git(['update-index', '--force-remove', p], { env }); continue; } const blob = await git(['hash-object', '-w', '--stdin'], { input: t }); await git(['update-index', '--add', '--cacheinfo', `100644,${blob},${p}`], { env }); }
      tree = await git(['write-tree', '--missing-ok'], { env });
    }
  } finally { fs.rmSync(ix, { force: true }); }
  const n = { GIT_AUTHOR_NAME: 'DualForge Studio', GIT_AUTHOR_EMAIL: 'studio@localhost', GIT_COMMITTER_NAME: 'DualForge Studio', GIT_COMMITTER_EMAIL: 'studio@localhost' };
  return git(['commit-tree', tree, ...(parent && !alone ? ['-p', parent] : []), ...(second ? ['-p', second] : [])], { input: message, env: (await git(['config', 'user.email'], { ok: true })) ? {} : n });
}
async function send(name, job) {
  if (!NAME.test(name)) throw new Error('The job\'s name: small letters, numbers and dashes only.');
  if (!KINDS.includes(job?.kind)) throw new Error('Choose what kind of job it is.');
  const text = JSON.stringify(job, null, 1);
  if (SECRET.test(text)) throw new Error('This job seems to hold a key. The repository is public, so I did not send it.');
  delete memos.heads;
  const H = await heads();
  if (['studio/', 'preview-dualforge-', 'gemini/'].some((p) => H[p + name])) throw new Error('A job with this name is already there. Give this one another name.');
  const sha = await commit(await fetchB(await tools()), { [`dualforge/inbox/${name}.json`]: text }, `DualForge job: ${job.title || name}`);
  await git(['push', '-q', 'origin', `${sha}:refs/heads/studio/${name}`]);
  delete memos.heads; delete memos.runs;
  return { sent: name };
}
// ---- clips Claude asks for: dualforge/film/<job>.json in the tools branch; the clips go back on preview-dualforge-<job>
const older = (a, b) => { const x = String(a).split('.').map(Number), y = String(b).split('.').map(Number); for (let i = 0; i < 3; i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) < (y[i] || 0); return false; };
const words = (p) => typeof p === 'string' ? p : [].concat(p?.lines || p || []).join('\n');   // a clip that a later Studio must make says {needs, lines}
async function films(version) {
  const b = await tools(); await fetchB(b);
  const L = (await git(['ls-tree', '--name-only', `refs/studio/${b}`, 'dualforge/film/'], { ok: true })).split('\n').filter((f) => /^dualforge\/film\/[a-z0-9][a-z0-9._-]*\.json$/.test(f)), H = await heads(), out = [];
  for (const f of L) {
    const name = path.basename(f, '.json'), job = parse(await show(b, f)), r = 'preview-dualforge-' + name;
    if (!job?.clips || job.closed) continue;
    let made = [];
    if (H[r]) { await fetchB(r); made = parse(await show(r, 'reply.json'))?.clips || []; }
    out.push({ name, title: String(job.title || name), made, clips: job.clips.filter((c) => /^[a-z0-9_-]{1,40}$/i.test(c.id || '') && c.prompt && !(c.prompt.needs && older(version, c.prompt.needs))).slice(0, 30).map((c) => ({ seconds: job.seconds, shape: job.shape, ...c, prompt: words(c.prompt), rev: crypto.createHash('sha1').update(JSON.stringify(c)).digest('hex').slice(0, 10) })) });
  }
  return out;
}
async function filmPictures(paths) {
  const b = await tools(), out = [];
  for (const p of (paths || []).slice(0, 5)) { if (!/^dualforge\/film\/[\w./-]+\.(jpe?g|png|webp)$/i.test(p) || p.includes('..')) throw new Error('This clip names a picture I may not use: ' + p); const data = await show(b, p, true); if (!data.length) throw new Error('This picture is missing: ' + p); out.push({ name: p, data }); }
  return out;
}
async function filmBack(name, title, clip, data, ext) {
  delete memos.heads;
  const r = 'preview-dualforge-' + name, H = await heads();
  let old = [], bad = [], tip = null;
  if (H[r]) { tip = await fetchB(r); const was = parse(await show(r, 'reply.json')); old = was?.clips || []; bad = was?.troubles || []; }
  bad = bad.filter((c) => c.id !== clip.clip);
  if (clip.why) bad.push({ id: clip.clip, rev: clip.rev, model: clip.model, why: clip.why });
  const clips = clip.why ? old : [...old.filter((c) => c.id !== clip.clip), { id: clip.clip, rev: clip.rev, file: `${clip.clip}.${ext}`, seconds_to_make: clip.took, model: clip.model }].sort((a, b) => a.id.localeCompare(b.id));
  const files = { ...(clip.why ? {} : { [`${clip.clip}.${ext}`]: data }), 'reply.json': JSON.stringify({ job: { title, kind: 'film' }, status: 'ok', clips, troubles: bad }, null, 1), 'report.md': `# ${title}\n\nFilmed on the plan, from the Studio.\n\n${[...clips.map((c) => `- ${c.id}: ${c.file}`), ...bad.map((c) => `- ${c.id}: NOT MADE. ${c.why}`)].join('\n')}\n` };
  await git(['push', '-q', 'origin', `${await commit(tip, files, `${clip.why ? 'Not made:' : 'Clip'} ${clip.clip}`)}:refs/heads/${r}`]);
  delete memos.heads;
}
async function accept(branch, into) {
  if (!branch.startsWith('gemini/') || /^(gemini\/|studio\/|preview-)/.test(into)) throw new Error('Choose a branch of yours to bring it into.');
  const a = await fetchB(into), b = await fetchB(branch);
  if ((await git(['merge-base', a, b], { ok: true })) === b) throw new Error('That work is already in this branch.');
  const r = (await git(['merge-tree', '--write-tree', a, b], { ok: true })).split('\n');
  if (!/^[0-9a-f]{40}$/.test(r[0])) throw new Error('Your git is too old for this button (it needs 2.38 or newer).');
  if (r.length > 1) throw new Error('Both sides changed the same lines, so I left everything as it was.');
  const sha = await commit(a, {}, `Bring in Gemini's work: ${branch}`, b, r[0]);
  await git(['push', '-q', 'origin', `${sha}:refs/heads/${into}`]);
  delete memos.heads;
  return { into, commit: sha.slice(0, 9) };
}
// ---- "Fix the film": the chapters, their videos, a copy of their code, and the orders to the render machines (fix.js)
const chapters = () => memo('chapters', 300, async () => { await open(); const b = await tools(); await fetchB(b); const j = parse(await show(b, 'dualforge/film/chapters.json')); if (!j?.chapters) throw new Error('I found no list of episodes in the repository.'); return j; });
/** What the whole film has in common: how things move, and the looks that were made once for all episodes, with their code. */
const memory = () => memo('memory', 600, async () => { await open(); const b = await tools(); await fetchB(b); const j = parse(await show(b, 'dualforge/film/memory.json')) || {}; for (const l of j.looks || []) { const f = {}; for (const n of l.files || []) if (/^\w+\.py$/.test(n) && /^[a-z]+$/.test(l.dir)) f[n] = await git(['show', `refs/studio/${b}:dualforge/film/looks/${l.dir}/${n}`], { raw: true }).then((t) => t.toString('utf8')); l.files = f; } return j; });
const repairs = async () => { await open(); const b = await tools(), out = []; await fetchB(b); for (const p of (parse(await show(b, 'dualforge/film/repairs.json'))?.repairs || []).filter((p) => /^[a-z0-9-]+$/.test(p.id || '') && /^[0-9a-f]{40}$/.test(p.base || '') && /^[0-9a-f]{40}$/.test(p.version || '') && /^preview-fix-[a-z0-9-]+$/.test(p.result || '') && p.to > p.from)) { const patch = (await show(b, `dualforge/film/repairs/${p.id}.patch`, true)).toString('utf8'); if (patch) out.push({ ...p, patch }); } return out; };
const timeline = (b) => memo('tl ' + b, 3600, async () => { await open(); await fetchB(b); const j = parse(await show(b, 'timeline.json')); if (!j) throw new Error('This version has no timing file.'); return j; });
const bringing = new Map();
/** A video of a preview branch, brought once and kept in data/films (40 to 90 MB for a whole episode). */
async function video(b, f = 'episode.mp4', at) {
  if (!/^preview-[\w.-]+$/.test(b) || !/^(episode|moment)\.mp4$/.test(f) || (at && !/^[0-9a-f]{40}$/.test(at))) throw new Error('That is not a video of the film.');
  await open(); if (!at || (await git(['cat-file', '-t', at], { ok: true })) !== 'commit') { const tip = await fetchB(b); at ||= tip; }
  const d = path.join(DATA, 'films'), to = path.join(d, `${at.slice(0, 16)}-${f}`);
  if (fs.existsSync(to)) return to;
  if (!bringing.has(to)) bringing.set(to, (async () => {
    fs.mkdirSync(d, { recursive: true });
    await new Promise((yes, no) => {
      const c = spawn('git', ['--git-dir', GIT, 'show', `${at}:${f}`], { windowsHide: true, env: { ...process.env, GIT_TERMINAL_PROMPT: '0' } }), o = fs.createWriteStream(to + '.part'); let err = '';
      const t = setTimeout(() => c.kill(), 30 * 60000); c.stderr.on('data', (x) => { err += x; }); c.stdout.pipe(o); c.on('error', no); o.on('error', no);
      c.on('close', (code) => { clearTimeout(t); o.end(() => (code || fs.statSync(to + '.part').size < 1000 ? no(new Error('The video did not come through: ' + (err.trim().slice(-200) || 'try again.'))) : yes())); });
    });
    fs.renameSync(to + '.part', to); return to;
  })().finally(() => bringing.delete(to)));
  return bringing.get(to);
}
async function workspace(dir, sha, b, only) {
  await open(); await fetchB(b);
  if ((await git(['cat-file', '-t', sha], { ok: true })) !== 'commit') await git(['fetch', '-q', '--no-tags', '--filter=blob:none', 'origin', sha]);
  fs.rmSync(dir, { recursive: true, force: true }); await git(['worktree', 'prune']);
  await git(['worktree', 'add', '-q', '--detach', '--no-checkout', dir, sha]);
  const w = (...a) => new Promise((yes, no) => { const c = spawn('git', ['-c', 'core.longpaths=true', '-C', dir, ...a], { windowsHide: true, env: { ...process.env, GIT_TERMINAL_PROMPT: '0' } }); let e = ''; const t = setTimeout(() => c.kill(), 15 * 60000); c.stderr.on('data', (x) => { e += x; }); c.on('error', no); c.on('close', (k) => { clearTimeout(t); k ? no(new Error('git: ' + e.trim().slice(-400))) : yes(); }); });
  await w('sparse-checkout', 'set', '--no-cone', ...only); await w('checkout', '-q', '--detach', sha);
}
async function leave(dir) { if (fs.existsSync(dir)) await git(['worktree', 'remove', '--force', dir], { ok: true }); fs.rmSync(dir, { recursive: true, force: true }); await git(['worktree', 'prune'], { ok: true }); }
async function pushCode(dir, sha, b) { if (!/^fix\/[a-z0-9-]+$/.test(b) || !/^[0-9a-f]{40}$/.test(sha)) throw new Error('That is not a fix.'); await git(['push', '-q', 'origin', `+${sha}:refs/heads/${b}`]); }
/** A parcel for the person's other Studio (already locked by the caller): one file on a branch of its own, gone once it is fetched. */
const PARCEL = 'studio-move';
async function park(bytes) { await open(); const sha = await commit(null, { 'parcel.bin': bytes }, 'DualForge Studio: moving house'); await git(['push', '-q', 'origin', `+${sha}:refs/heads/${PARCEL}`]); }
async function parked() { await open(); delete memos.heads; const H = await heads(); if (!H[PARCEL]) throw new Error('Nothing is waiting to be moved. Press “Move my fixes” in the other Studio first.'); await fetchB(PARCEL); const b = await show(PARCEL, 'parcel.bin', true); if (!b?.length) throw new Error('GitHub did not give me the parcel. Try again in a minute.'); return b; }
// ---- the night work: what is laid down on a branch of its own, by the Studio, by the machine on GitHub and by the phone
async function put(b, files, message, anew, alone) {                             // anew: the branch starts again from the tools' branch; alone: it keeps no history, only how things stand
  await open();
  for (let k = 0; ; k++) {
    delete memos.heads; const H = await heads(), from = anew ? await fetchB(await tools()) : H[b] ? await fetchB(b) : null, sha = await commit(from, files, message, null, null, alone);
    try { await git(['push', '-q', ...(alone ? [`--force-with-lease=refs/heads/${b}:${from ? H[b] : ''}`] : []), 'origin', `${anew ? '+' : ''}${sha}:refs/heads/${b}`]); delete memos.heads; return sha; } catch (e) { if (k >= 4 || !/reject|fetch first|non-fast|failed to push|cannot lock|stale info/i.test(e.message)) throw e; await new Promise((r) => setTimeout(r, 1000 * 2 ** k)); }
  }
}
/** Files of a branch under a folder, as {path: bytes}; those that `skip` names are left out. */
async function take(b, dir, skip = () => false) {
  await open(); delete memos.heads; if (!(await heads())[b]) return null; await fetchB(b);
  const L = (await git(['ls-tree', '-r', '--name-only', `refs/studio/${b}`, ...(dir ? ['--', dir] : [])])).split('\n').filter((p) => p && !skip(p)), out = {};
  await bring(b, L); for (const p of L) out[p] = await show(b, p, true); return out;
}
async function unpark() { await git(['push', '-q', 'origin', `:refs/heads/${PARCEL}`], { ok: true }); delete memos.heads; }
async function order(name, job) {
  if (!NAME.test(name.slice(0, 50)) || !/^[a-z0-9-]+$/.test(name)) throw new Error('That is not an order.');
  const sha = await commit(await fetchB(await tools()), { [`dualforge/fix/${name}.json`]: JSON.stringify(job, null, 1) }, `Fix the film: render ${name}`);
  await git(['push', '-q', 'origin', `${sha}:refs/heads/studio/${name}`]); delete memos.heads;
}
/** How far GitHub's machines are with an order. The repository is public, so this needs no key; without an answer the Studio just waits. */
const watched = new Map();
async function machines(name) {
  const r = /([\w.-]+)\/([\w.-]+?)(?:\.git)?\/?$/.exec(settings().repo || ''), w = watched.get(name) || { at: 0 }; watched.set(name, w);
  if (!r || /^\/|^\w:/.test(settings().repo) || Date.now() - w.at < 120000) return w.now || null;
  w.at = Date.now();
  const get = async (p) => { const a = await fetch(`https://api.github.com/repos/${r[1]}/${r[2]}/actions/${p}`, { headers: { 'User-Agent': 'DualForge-Studio', Accept: 'application/vnd.github+json' }, signal: AbortSignal.timeout(15000) }); if (!a.ok) throw new Error(String(a.status)); return a.json(); };
  try {
    if (!w.id) { const run = (await get(`runs?branch=${encodeURIComponent('studio/' + name)}&per_page=1`)).workflow_runs?.[0]; if (!run) return null; w.id = run.id; w.url = run.html_url; }
    const J = (await get(`runs/${w.id}/jobs?per_page=60`)).jobs || [], R = J.filter((j) => /^render/.test(j.name)), over = J.length && J.every((j) => j.status === 'completed');
    w.now = { url: w.url, of: R.length, done: R.filter((j) => j.status === 'completed').length, busy: R.filter((j) => j.status === 'in_progress').length, over: !!over };
  } catch { /* no network, or asked too often: the next time */ }
  return w.now || null;
}
const done = (name) => (/^fix-[a-z0-9-]+$/.test(name) ? git(['push', '-q', 'origin', '--delete', `refs/heads/studio/${name}`], { ok: true }) : null);
async function answer(b, round) {
  if (!(await heads())[b]) return null;
  const sha = await fetchB(b), run = parse(await show(b, 'run.json'));
  return run?.round === round ? { run, sha, sheet: await show(b, 'sheet.jpg', true), scene: run.kind === 'around' ? await show(b, 'scene.jpg', true) : null } : null;
}
async function picture(job, p) { const b = 'preview-dualforge-' + job; if (!BRANCH.test(b) || b.includes('..')) return null; return show(b, p, true); }
async function update(dir, names) {
  delete memos.heads;
  const b = await tools(); await fetchB(b);
  const now = /const OWN = (\[[^\]]*\])/.exec((await show(b, 'dualforge/studio/server.js', true)).toString('utf8'));   // the newest one knows best what belongs to it
  if (now) names = [...new Set([...names, ...JSON.parse(now[1].replace(/'/g, '"'))])].filter((f) => /^[\w() -]+\.\w+$/.test(f));
  const L = await Promise.all(names.map((f) => show(b, 'dualforge/studio/' + f, true)));
  if (!L[names.indexOf('server.js')].length || !L[names.indexOf('index.html')].length) throw new Error('I found no newer Studio in the repository.');
  const done = [], same = (x) => x.toString('utf8').replace(/\r\n/g, '\n');
  names.forEach((f, i) => { const p = path.join(dir, f), now = fs.existsSync(p) ? fs.readFileSync(p) : null; if (L[i].length && (!now || same(now) !== same(L[i]))) { if (now) fs.writeFileSync(p + '.old', now); fs.writeFileSync(p, L[i]); done.push(f); } });
  return { changed: done };
}
module.exports = { put, take, tools, park, parked, unpark, chapters, memory, repairs, timeline, video, workspace, leave, pushCode, order, machines, done, answer, films, filmPictures, filmBack, start, state, read, send, accept, picture, update, forget: () => { for (const k of Object.keys(memos)) delete memos[k]; } };
