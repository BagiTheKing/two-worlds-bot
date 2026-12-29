'use strict';
// Runs the two helpers that are already installed and signed in on this computer: `agy` (Gemini) and `claude`.
// They are started as they are, by you, on your own plans. Nothing here reads, stores or passes on a login.
const { spawn, execFile } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const WIN = process.platform === 'win32';
const NAME = { gemini: 'agy', claude: 'claude' };
const SAFE_ARG = /^[^"%\r\n&|<>^!]*$/;
// Gemini's list has two columns now: an ID and a name. Only the name is a model's name to it (an older choice may hold both).
const columns = (m) => String(m || '').trim().split(/\t+| {2,}/).map((x) => x.trim()).filter(Boolean);
const modelName = (m) => columns(m).pop() || '';
const ownLevel = (m) => /(?:-|\()(?:low|medium|high|xhigh|max|extra)\)?$/i.test(modelName(m));      // the name says how long it thinks: nothing to add
const cache = {};

function execP(file, args, opt = {}) {
  return new Promise((ok) => execFile(file, args, { windowsHide: true, timeout: 20000, maxBuffer: 64e6, ...opt }, (err, out, errOut) => ok({ code: err ? (err.code ?? 1) : 0, out: String(out || ''), err: String(errOut || (err && err.message) || '') })));
}

function command(exe, args) {
  // a .cmd or .bat needs cmd.exe; every argument is checked, because cmd.exe reads some characters as orders
  if (WIN && /\.(cmd|bat)$/i.test(exe)) {
    for (const a of args) if (!SAFE_ARG.test(a)) throw new Error('This text cannot be passed to ' + path.basename(exe) + ' on Windows.');
    return { file: process.env.ComSpec || 'cmd.exe', args: ['/d', '/s', '/c', '"' + [exe, ...args].map((a) => '"' + a + '"').join(' ') + '"'], opt: { windowsVerbatimArguments: true } };
  }
  return { file: exe, args, opt: {} };
}

async function find(who, settings = {}) {
  const own = settings[who + 'Path'];
  if (own) return fs.existsSync(own) ? own : null;
  const r = await execP(WIN ? 'where' : 'which', [NAME[who]]);
  const L = r.code ? [] : r.out.split(/\r?\n/).map((x) => x.trim()).filter(Boolean);
  const pick = L.find((x) => /\.exe$/i.test(x)) || L.find((x) => /\.(cmd|bat)$/i.test(x)) || (WIN ? null : L[0]);
  if (pick) return pick;
  const h = os.homedir();
  const more = WIN ? [path.join(h, '.local', 'bin', NAME[who] + '.exe'), path.join(process.env.LOCALAPPDATA || h, NAME[who], 'bin', NAME[who] + '.exe'), path.join(process.env.APPDATA || h, 'npm', NAME[who] + '.cmd')]
    : [path.join(h, '.local/bin', NAME[who]), '/usr/local/bin/' + NAME[who], '/opt/homebrew/bin/' + NAME[who]];
  return more.find((x) => fs.existsSync(x)) || null;
}

async function info(who, settings = {}, fresh = false) {
  const k = who + (settings[who + 'Path'] || '');
  if (!fresh && cache[k]) return cache[k];
  const exe = await find(who, settings);
  if (!exe) return { exe: null, version: null, help: '' };
  const one = async (a) => { const c = command(exe, [a]); const r = await execP(c.file, c.args, { ...c.opt, env: env(who) }); return r.out + r.err; };
  const [v, help] = await Promise.all([one('--version'), one('--help')]);
  return (cache[k] = { exe, version: (v.trim().split(/\r?\n/)[0] || 'installed').slice(0, 60), help });
}

const own = { gemini: {}, claude: {} };                                         // (the night work on GitHub gives each its own key, and nobody the other's)
function env(who) {
  const e = { ...process.env };
  if (e.DUALFORGE_NIGHT) for (const k of Object.keys(e)) if (/^(GIT_CONFIG_|GITHUB_|ACTIONS_|RUNNER_)/.test(k)) delete e[k];
  for (const k of Object.keys(e)) if (k === 'CLAUDECODE' || k.startsWith('CLAUDE_CODE_ENTRYPOINT')) delete e[k];
  return Object.assign(e, own[who]);
}

// ---- what each one prints while it works
function readClaude(o, s) {
  if (o.session_id) s.session = o.session_id;
  if (o.type === 'stream_event' && o.event?.delta?.type === 'text_delta') s.delta(o.event.delta.text);
  if (o.type === 'assistant') for (const b of o.message?.content || []) {
    if (b.type === 'text') s.last = b.text;
    if (b.type === 'tool_use') s.log(b.name + (b.input?.file_path ? ' ' + path.basename(b.input.file_path) : ''));
  }
  if (o.type === 'result') {
    if (typeof o.result === 'string') s.final = o.result;
    if (o.is_error || String(o.subtype || '').startsWith('error')) s.bad = o.result || o.subtype || 'error';
    const u = o.usage || {};
    s.usage = { read: (u.input_tokens || 0) + (u.cache_creation_input_tokens || 0) + (u.cache_read_input_tokens || 0), wrote: u.output_tokens || 0, usd: o.total_cost_usd || 0 };
  }
}

function readGemini(o, s) {
  const r = o.result && typeof o.result === 'object' ? o.result : o;
  const id = o.conversation_id || r.conversation_id || o.init?.conversation_id;
  if (id) s.session = id;
  const u = o.step_update || (o.event === 'step_update' ? o : null);
  if (u) {
    if (typeof u.text_delta === 'string') s.delta(u.text_delta);
    else if (typeof u.text === 'string' && /agent|response/i.test(u.type || u.step_type || '')) s.last = u.text;
    const tool = u.tool_name || u.name;
    if (tool) s.log(String(tool));
  } else if (typeof o.text_delta === 'string') s.delta(o.text_delta);
  if (typeof r.response === 'string') s.final = r.response;
  else if (typeof o.result === 'string') s.final = o.result;
  if (r.error || /^(ERROR|FAILED|TIMEOUT)/i.test(r.status || '')) s.bad = typeof r.error === 'string' ? r.error : JSON.stringify(r.error || r.status);
  const g = r.usage;
  if (g) {
    const n = (...k) => k.map((x) => g[x]).find((x) => typeof x === 'number') || 0;
    s.usage = { read: n('input_tokens', 'prompt_tokens', 'inputTokens', 'prompt_token_count'), wrote: n('output_tokens', 'completion_tokens', 'outputTokens', 'candidates_token_count') + n('thinking_tokens', 'thoughts_token_count'), usd: 0 };
  }
}

const LIMIT = /usage limit|(?:hit|reached|exceeded) (?:your|the) [\w -]{0,30}limit|(?:session|weekly|daily|hourly) limit|rate.?limit|quota|resource.?exhausted|too many requests|\b429\b|limit (?:will )?reset|out of (?:extra )?usage/i;
const LOGIN = /not logged in|log ?in|authenticat|sign in|unauthori[sz]ed|\b401\b/i;

function kill(child) {
  if (!child?.pid) return;
  child.stopped = true;
  if (WIN) spawn('taskkill', ['/pid', String(child.pid), '/t', '/f'], { windowsHide: true });
  else try { process.kill(-child.pid, 'SIGTERM'); } catch { try { child.kill(); } catch { /* gone */ } }
}

/**
 * One turn. o = { who, prompt, cwd, model, effort, mode: 'think' | 'read' | 'edit', session, lean, minutes, settings, onDelta, onLog, hold(child) }
 * think: no tools at all (Claude only: the cheapest call there is); read: may look, not change; edit: may change files in cwd.
 */
async function run(o) {
  if (o.who !== 'gemini') return once(o);
  o = { ...o, model: modelName(o.model) };
  try { return await withoutCommands(o); } catch (e) {
    // the names changed since the choice was made: the same model under its other name, without the person
    if (!/not recognized as a known model|invalid model selection/i.test(e.message)) throw e;
    const other = (await rows(o.settings)).find((r) => r.includes(o.model))?.find((x) => x !== o.model);
    if (!other) throw e;
    o.onLog?.('its model is called ' + other + ' now');
    return withoutCommands({ ...o, model: other });
  }
}
async function withoutCommands(o) {
  // Gemini works here with its own file tools only. If it reaches for a terminal command all the same, that is refused (nobody is
  // there to say yes) and it may stop without a word: then it is told so and goes on where it was, without the person.
  let p = NO_COMMANDS + o.prompt, session = o.session;
  for (let k = 0; ; k++) {
    try { return await once({ ...o, prompt: p, session }); } catch (e) {
      if (e.kind !== 'refused' || k >= 3) throw e;
      o.onLog?.('was refused a command, goes on without it');
      if (e.session) { session = e.session; p = NO_COMMANDS + 'You tried to run a terminal command. It was refused, and you stopped without an answer. Do the same thing with your file tools instead, or leave it out. Go on with the task from where you were, finish it, and give the answer in the form that was asked for.'; }
    }
  }
}
const NO_COMMANDS = '(How you work here: open, search, list and change files with your own file tools only. Never run a terminal command, not even to look, search or test: every command is refused here and nobody can allow it. Never ask for a permission; always finish with an answer.)\n\n';
const REFUSED = /auto-denied|headless mode (?:cannot|can't) prompt|required the "?\w+"? permission/i;
async function once(o) {
  const t0 = Date.now();
  const I = await info(o.who, o.settings);
  if (!I.exe) throw Object.assign(new Error(`${o.who === 'claude' ? 'Claude' : 'Gemini'} is not installed on this computer: I can't find "${NAME[o.who]}".`), { kind: 'missing' });
  const has = (f) => !/--\w/.test(I.help) || I.help.includes(f);                 // (no readable help: assume the documented flags)
  const args = [];
  let stdin = null;
  if (o.model && !SAFE_ARG.test(o.model)) throw new Error('That model name has characters it can\'t have.');
  if (o.who === 'claude') {
    args.push('-p', '--output-format', 'stream-json', '--verbose', '--include-partial-messages');
    if (o.model) args.push('--model', o.model);
    if (o.effort && has('--effort')) args.push('--effort', o.effort);
    if (o.lean) {
      args.push('--tools', o.mode === 'edit' ? 'Read,Edit,Write,Grep,Glob' : o.mode === 'read' ? 'Read,Grep,Glob' : '', '--strict-mcp-config', '--setting-sources', '');
      if (has('--disable-slash-commands')) args.push('--disable-slash-commands');
      args.push('--system-prompt', 'You are the careful half of a two-person team. Follow the message exactly and keep it short.');
      if (!o.session && !o.keep) args.push('--no-session-persistence');
    }
    args.push('--permission-mode', o.mode === 'edit' ? 'acceptEdits' : o.lean ? 'dontAsk' : 'plan');
    if (o.lean && o.mode === 'read') args.push('--allowedTools', 'Read,Grep,Glob');
    if (o.session) args.push('--resume', o.session);
    stdin = o.prompt;
  } else {
    if (has('--output-format')) args.push('--output-format', /json/.test(I.help) && !/stream-json/.test(I.help) ? 'json' : 'stream-json');
    if (o.model) args.push('--model', o.model);
    if (o.effort && !ownLevel(o.model) && has('--effort')) args.push('--effort', o.effort);
    if (has('--mode')) args.push('--mode', o.mode === 'edit' ? 'accept-edits' : 'plan');
    if (o.session && has('--conversation')) args.push('--conversation', o.session);
    const shim = WIN && /\.(cmd|bat)$/i.test(I.exe);
    if (o.prompt.length > 24000 || shim) {                                        // too long for a command line: it reads its task from a file
      const d = path.join(o.cwd, '.dualforge');
      fs.mkdirSync(d, { recursive: true });
      fs.writeFileSync(path.join(d, 'task.md'), o.prompt);
      await hide(o.cwd);
      args.push('-p', 'Read the whole file .dualforge/task.md in this folder, then do exactly what it says.');
    } else args.push('-p', o.prompt);
  }
  const c = command(I.exe, args);
  return new Promise((ok, no) => {
    const child = spawn(c.file, c.args, { cwd: o.cwd, env: env(o.who), windowsHide: true, detached: !WIN, stdio: ['pipe', 'pipe', 'pipe'], ...c.opt });
    o.hold?.(child);
    let text = '', plain = '', err = '', buf = '', late = false;
    const s = { session: o.session || null, last: '', final: null, bad: null, usage: null, delta(x) { text += x; o.onDelta?.(x); }, log(x) { o.onLog?.(x); } };
    const line = (l) => {
      if (!l.trim()) return;
      let j;
      try { j = JSON.parse(l); } catch { plain += l + '\n'; return; }
      if (j && typeof j === 'object') (o.who === 'claude' ? readClaude : readGemini)(j, s); else plain += l + '\n';
    };
    const dec = new (require('string_decoder').StringDecoder)('utf8');
    child.stdout.on('data', (d) => { buf += dec.write(d); let i; while ((i = buf.indexOf('\n')) >= 0) { line(buf.slice(0, i)); buf = buf.slice(i + 1); } });
    child.stderr.on('data', (d) => { err = (err + d).slice(-4000); });
    child.stdin.on('error', () => {});
    child.stdin.end(stdin || undefined);
    const timer = setTimeout(() => { late = true; kill(child); }, (o.minutes || 30) * 60000);
    child.on('error', (e) => { clearTimeout(timer); no(e); });
    child.on('close', (code) => {
      clearTimeout(timer);
      line(buf);
      if (s.final == null && !text && plain.trim().startsWith('{')) try { (o.who === 'claude' ? readClaude : readGemini)(JSON.parse(plain), s); } catch { /* it was not one JSON answer over several lines */ }
      const out = (s.final ?? (text || s.last || plain)).trim();
      const why = late ? `it took more than ${o.minutes || 30} minutes` : s.bad || (code && !out ? err.trim() || `it stopped with code ${code}` : !out && o.mode !== 'edit' ? err.trim() || 'it gave no answer' : null);
      const refused = o.who === 'gemini' && !out && !late && !child.stopped && !LIMIT.test(err) && REFUSED.test(err + (why || ''));
      if (why || refused) {
        const m = String(why || err.trim()).slice(-1500);
        return no(Object.assign(new Error(m), { kind: refused ? 'refused' : LIMIT.test(m) ? 'limit' : LOGIN.test(m) ? 'login' : late ? 'late' : 'failed', session: s.session, usage: s.usage }));
      }
      const u = s.usage || { read: Math.round(o.prompt.length / 4), wrote: Math.round(out.length / 4), usd: 0, guess: true };
      ok({ text: out, session: s.session, usage: u, seconds: Math.round((Date.now() - t0) / 1000) });
    });
  });
}

async function hide(cwd) {
  // .dualforge is a working note, never part of the project
  const r = await execP('git', ['-C', cwd, 'rev-parse', '--git-common-dir']);
  if (r.code) return;
  const f = path.resolve(cwd, r.out.trim(), 'info', 'exclude');
  const t = fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : '';
  if (!t.includes('.dualforge/')) { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, t.replace(/\n?$/, '\n') + '.dualforge/\n'); }
}

/** The JSON in an answer, whatever was written around it. */
function json(t) {
  const tries = [t, ...[...t.matchAll(/```(?:json)?\s*\n([\s\S]*?)```/g)].map((m) => m[1]).reverse(), t.slice(t.indexOf('{'), t.lastIndexOf('}') + 1)];
  for (const x of tries) try { const j = JSON.parse(x); if (j && typeof j === 'object') return j; } catch { /* next */ }
  return null;
}

async function quota(settings) {
  const I = await info('gemini', settings);
  if (!I.exe) return 'Gemini is not installed on this computer.';
  const ask = (...a) => { const c = command(I.exe, a); return execP(c.file, c.args, { ...c.opt, env: env('gemini') }); };
  let r = await ask('usage', '--json');
  if (r.code) r = await ask('usage');
  return (r.out || r.err || 'No answer.').trim().slice(0, 4000);
}

const models = async (settings) => [...new Set((await rows(settings)).map((r) => r[r.length - 1]))];
async function rows(settings) {
  const I = await info('gemini', settings);
  if (!I.exe) return [];
  const c = command(I.exe, ['models']), r = await execP(c.file, c.args, { ...c.opt, env: env('gemini') });
  return r.code ? [] : r.out.replace(/\x1b\[[0-9;]*m/g, '').split(/\r?\n/).map((x) => x.trim().replace(/^[-*•]\s*/, '')).filter((x) => x && x.length < 120 && SAFE_ARG.test(x)).map(columns).slice(0, 60);
}

module.exports = { LIMIT, own, models, modelName, ownLevel, run, info, json, kill, execP, hide, quota, WIN };
