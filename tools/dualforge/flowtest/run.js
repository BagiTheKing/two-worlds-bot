'use strict';
// Tests the Studio's filming (dualforge/studio/flow.js) against a stand-in of the Flow page. `node run.js script` uses fixed answers,
// `node run.js gemini` asks the real Gemini (GEMINI_API_KEY..., and the model's name found by asking Google). No real clip is made.
const http = require('http'), fs = require('fs'), os = require('os'), path = require('path'), assert = require('assert');
const flow = require('../../../dualforge/studio/flow.js'), cli = require('../../../dualforge/studio/cli.js');
const D = fs.mkdtempSync(path.join(os.tmpdir(), 'flow')), clip = process.env.CLIP; let state = null;
const S = http.createServer((q, r) => { if (q.url === '/state') { let t = ''; q.on('data', (d) => t += d); q.on('end', () => { state = JSON.parse(t); r.end(); }); return; } if (q.url === '/clip.mp4') { r.setHeader('Content-Type', 'video/mp4'); return r.end(fs.readFileSync(clip)); } r.setHeader('Content-Type', 'text/html'); r.end(fs.readFileSync(path.join(__dirname, 'page.html'))); });
const API = 'https://generativelanguage.googleapis.com/v1beta/', talks = new Map(); let calls = 0, said = [];
const KEYS = ['', '_2', '_3', '_4'].map((k) => process.env['GEMINI_API_KEY' + k]).filter(Boolean); let model;
async function gemini(o) {
  if (!model) { const L = (await (await fetch(API + 'models?pageSize=1000', { headers: { 'x-goog-api-key': KEYS[0] } })).json()).models; model = L.filter((m) => /generateContent/.test(m.supportedGenerationMethods) && /models\/gemini-[\d.]+-flash$/.test(m.name)).sort((a, b) => parseFloat(b.name.split('-')[1]) - parseFloat(a.name.split('-')[1])).map((m) => m.name); }
  const id = o.session || String(talks.size + 1), T = talks.get(id) || []; talks.set(id, T); T.push({ role: 'user', parts: [{ text: o.prompt }] });
  for (let i = 0; i < 16; i++) {
    let why;
    try {
      const r = await fetch(`${API}${model[i % Math.min(4, model.length)]}:generateContent`, { method: 'POST', signal: AbortSignal.timeout(75000), headers: { 'x-goog-api-key': KEYS[(i >> 1) % KEYS.length], 'Content-Type': 'application/json' }, body: JSON.stringify({ contents: T }) }), j = await r.json();
      const t = j.candidates?.[0]?.content?.parts?.filter((p) => !p.thought).map((p) => p.text || '').join('');
      if (t) { calls++; T.push({ role: 'model', parts: [{ text: t }] }); said.push(t.replace(/\s+/g, ' ').slice(0, 300)); return { text: t, session: id }; }
      why = r.status;
    } catch (e) { why = e.name; }
    console.log('waiting:', why); await new Promise((y) => setTimeout(y, 5000));
  }
  throw new Error('Gemini did not answer');
}
const n = (o, rx, any) => +(o.prompt.slice(o.prompt.lastIndexOf('THE PAGE NOW')).split('\n').find((l) => rx.test(l) && (any || !/covered/.test(l))) || '0').split('.')[0];
const PLAN = [[/Got it/], [/Upgrade to Ultra/], [/New project/], [/Image crop/], [/tab "Video"/], [/tab "8s"/], [/tab "x1"/], [/tab "16:9"/], [/Omni 1\.2 Flash/], [/Veo 3\.1 - Quality/], [/textbox/, 'prompt'], [/Add ingredients/], [/Upload media/, 'pictures'], ['wait', 2], [/Video crop/], [/arrow_forward Create/, 'click', true], ['key'], [/arrow_forward Create/, 'click', false, 'Omni 1.2 Flash'], [/arrow_forward Create/, 'click', false, 'Veo 3.1 - Quality'], ['wait', 3], [/More options/], [/download Download/], [/720p Original/]];
let step = 0;
let trips = 0;
const script = async (o) => { if ((step === 3 || step === 16) && !(trips & (step === 3 ? 1 : 2))) { trips |= step === 3 ? 1 : 2; throw new Error('503 overloaded'); } const p = PLAN[step++]; calls++; const t = p?.[0] === 'key' ? '{"do":[{"act":"key","key":"Escape"}]}' : !p ? '{"done":true}' : p[0] === 'wait' ? JSON.stringify({ do: [{ act: 'wait', seconds: p[1] }] }) : JSON.stringify({ model: p[3], do: [{ act: p[1] || 'click', n: n(o, p[0], p[2]) }] }); return { text: t, session: 'a' }; };
S.listen(0, '127.0.0.1', async () => {
  const real = process.argv[2] === 'gemini', at = `http://127.0.0.1:${S.address().port}/`;
  flow.init(D); fs.mkdirSync(path.join(D, 'media')); flow._test(at + (real ? '' : '?fast'), /^127\.0\.0\.1$/);
  const refs = ['a.jpg', 'b.jpg'].map((f) => { fs.writeFileSync(path.join(D, f), 'x'.repeat(50)); return path.join(D, f); }), prompt = 'The yellow hero jumps off the bridge and catches the flying cube in mid-air, "hard", with real weight.';
  let bad = 0;
  try {
    const clipJob = { id: 'one', prompt, seconds: 8, shape: '16:9', model: 'the best quality Veo the menu offers, never a Fast, Lite or Flash one' }, b = await flow.film(clipJob, { refs, settings: {}, brain: real ? gemini : script, quick: true, minutes: 25, say: (t) => console.log('  -', t) });
    console.log('state:', JSON.stringify(state)); assert.equal(b.length, fs.statSync(clip).size); assert.equal(state.prompt.trim(), prompt); assert.deepEqual(state.refs, ['picture1.jpg', 'picture2.jpg']);
    assert.deepEqual([state.video, state.shape, state.n, state.secs, state.made, state.bought], [true, '16:9', 1, 8, 1, false]);
    assert.equal(state.model, 'Veo 3.1 - Quality'); assert.match(clipJob.model_used || '', /Quality/);
    console.log(`PASS in ${calls} answers`);
  } catch (e) { bad = 1; console.log('FAIL', e.kind || '', e.message); }
  if (real) console.log(said.join('\n').replace(/gemini-[\w.-]+/g, '[a model]'));
  await flow.shut(); S.close(); setTimeout(() => process.exit(bad), 500);
});
