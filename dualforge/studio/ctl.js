'use strict';
// Used by the command `studio` on a server: talks to the Studio that is running there. node ctl.js link | test | update | status
const at = `http://127.0.0.1:${+process.env.DUALFORGE_PORT || 4321}`;
let key;
async function api(p, d) {
  key ||= /KEY = "([\w-]+)"/.exec(await (await fetch(at + '/')).text())?.[1];
  const r = await (await fetch(at + p, { method: d ? 'POST' : 'GET', headers: { 'X-Studio': key }, body: d && JSON.stringify(d) })).json();
  if (r.trouble) throw new Error(r.trouble);
  return r;
}
/** Two rows of the code in one line of text, black on white whatever the colours of the terminal are. */
function draw(rows) {
  const n = rows.length, on = (r, c) => rows[r]?.[c] === '1', L = [];
  for (let r = -2; r < n + 2; r += 2) L.push('  \x1b[30;107m' + Array.from({ length: n + 4 }, (_, c) => (on(r, c - 2) ? (on(r + 1, c - 2) ? '█' : '▀') : on(r + 1, c - 2) ? '▄' : ' ')).join('') + '\x1b[0m');
  return L.join('\n');
}
const DO = {
  link: async () => {
    const c = await api('/api/phone/code', {}), d = c.doors[0];
    console.log(`\nOn your phone: open Tailscale and switch it on. Then point the camera at this:\n\n${draw(d.qr)}\n\nOr open  ${d.at}  and write  ${c.code}\nGood for ten minutes and one phone.\n`);
    const had = (await api('/api/phone')).phones.length, end = Date.now() + 600000;
    if (!process.stdout.isTTY) return;
    console.log('Waiting for your phone… (Ctrl+C to stop waiting)');
    while (Date.now() < end) { await new Promise((y) => setTimeout(y, 1500)); if ((await api('/api/phone')).phones.length > had) return console.log('\nYour phone is linked. Add the page to its home screen and it opens like an app.\n'); }
    throw new Error('Nobody used the code. Type  sudo studio link  for a new one.');
  },
  test: async () => { const r = await api('/api/test', {}); for (const x of r.out) console.log(`${x.ok ? 'Works:  ' : 'PROBLEM:'} ${x.name}. ${x.text}`); if (r.out.some((x) => !x.ok)) process.exitCode = 1; },
  update: async () => { const r = await api('/api/update', {}); console.log(r.changed.length ? 'The Studio is updated and starts again as soon as nothing is being worked on.' : 'The Studio is already the newest version.'); },
  status: async () => { const s = await api('/api/start'), p = await api('/api/phone'); console.log(`Studio ${s.version} is running.\nPhones open: ${p.addresses.map((a) => `http://${a.ip}:${p.port}`).join(', ') || 'nothing yet, Tailscale is not connected'}\nLinked phones: ${p.phones.length}`); }
};
(async () => {
  const f = DO[process.argv[2]]; if (!f) throw new Error('Unknown command.');
  for (let i = 0; ; i++) { try { await fetch(at + '/'); break; } catch { if (i > 20) throw new Error('The Studio is not running. Look at  sudo studio log'); await new Promise((y) => setTimeout(y, 1000)); } }
  await f();
})().catch((e) => { console.error(e.message); process.exit(1); });
