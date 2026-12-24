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
async function open() {
  const r = repo();
  if (ready === r) return;
  if (!fs.existsSync(GIT)) await new Promise((y, n) => spawn('git', ['init', '-q', '--bare', GIT], { windowsHide: true }).on('error', n).on('close', y));
  await git(['config', 'remote.origin.url', /:\/\/|^[/\\]|^[A-Za-z]:/.test(r) ? r : `https://github.com/${r}.git`]);
  await git(['config', 'remote.origin.promisor', 'true']);                         // files come only when they are looked at
  await git(['config', 'remote.origin.partialclonefilter', 'blob:none']);
  ready = r;
}
async function fetchB(b) {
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
  for (const b of Object.keys(H)) for (const [pre, k] of [['preview-dualforge-', 'reply'], ['studio/', 'sent'], ['gemini/', 'pushed']]) if (b.startsWith(pre)) (J[b.slice(pre.length)] ??= {})[k] = b;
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
async function commit(parent, files, message, second, tree) {
  const ix = path.join(DATA, 'index_' + crypto.randomBytes(4).toString('hex')), env = { GIT_INDEX_FILE: ix };
  try {
    if (!tree) {
      await git(parent ? ['read-tree', parent] : ['read-tree', '--empty'], { env });
      for (const [p, t] of Object.entries(files)) { const blob = await git(['hash-object', '-w', '--stdin'], { input: t }); await git(['update-index', '--add', '--cacheinfo', `100644,${blob},${p}`], { env }); }
      tree = await git(['write-tree', '--missing-ok'], { env });
    }
  } finally { fs.rmSync(ix, { force: true }); }
  const n = { GIT_AUTHOR_NAME: 'DualForge Studio', GIT_AUTHOR_EMAIL: 'studio@localhost', GIT_COMMITTER_NAME: 'DualForge Studio', GIT_COMMITTER_EMAIL: 'studio@localhost' };
  return git(['commit-tree', tree, ...(parent ? ['-p', parent] : []), ...(second ? ['-p', second] : [])], { input: message, env: (await git(['config', 'user.email'], { ok: true })) ? {} : n });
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
module.exports = { films, filmPictures, filmBack, start, state, read, send, accept, picture, update, forget: () => { for (const k of Object.keys(memos)) delete memos[k]; } };
