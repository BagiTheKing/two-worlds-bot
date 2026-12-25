'use strict';
const fs = require('fs'), os = require('os'), path = require('path'), { execFileSync, spawnSync } = require('child_process');
const keys = [1, 2, 3, 4].map((i) => process.env['GEMINI_API_KEY_' + i]).filter(Boolean);
const base = { ...process.env }; for (const k of Object.keys(base)) if (/^(GEMINI_API_KEY|CLAUDE_CODE_OAUTH|NIGHT_KEY|GITHUB_PUSH)/.test(k)) delete base[k];
fs.mkdirSync(path.join(os.homedir(), '.gemini/antigravity-cli'), { recursive: true });
fs.writeFileSync(path.join(os.homedir(), '.gemini/antigravity-cli/settings.json'), JSON.stringify({ modelProvider: 'gemini' }));
console.log('keys', keys.length, 'claude token', !!process.env.CLAUDE_CODE_OAUTH_TOKEN);
const go = (k, args, cwd, s = 170) => { const r = spawnSync('agy', args, { cwd, env: { ...base, GEMINI_API_KEY: k }, encoding: 'utf8', timeout: s * 1000 }); console.log('>>> agy', args.join(' ').slice(0, 160), '->', r.status, r.signal || ''); console.log((r.stdout || '').slice(-2500)); console.log('ERR', (r.stderr || '').slice(-1500)); return r; };
go(keys[0], ['--version']); go(keys[0], ['--help']);
const m = go(keys[0], ['models']);
const L = (m.stdout || '').split('\n').map((x) => x.trim().split(/\t+| {2,}/).pop()).filter((x) => /gemini/i.test(x));
for (const name of L.slice(0, 5)) { const d = fs.mkdtempSync('/tmp/p'); go(keys[0], ['--output-format', 'json', '--model', name, '--mode', 'accept-edits', '-p', 'Write a file named hello.txt in this folder that holds the word yes, with your file tool, then answer done.'], d, 100); console.log('FILE', fs.readdirSync(d)); }
for (const k of keys.slice(1)) go(k, ['--output-format', 'json', '-p', 'Answer with the one word: yes'], fs.mkdtempSync('/tmp/p'), 60);
const c = spawnSync('claude', ['--version'], { encoding: 'utf8' }); console.log('claude', c.stdout, c.stderr);
