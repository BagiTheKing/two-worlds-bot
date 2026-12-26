// which of Google's models a free key may use, with a real small job each (temporary)
const {spawnSync}=require('child_process'),fs=require('fs'),os=require('os'),path=require('path');
const g=path.join(os.homedir(),'.gemini','antigravity-cli');fs.mkdirSync(g,{recursive:true});fs.writeFileSync(path.join(g,'settings.json'),JSON.stringify({modelProvider:'gemini'}));
const keys=[1,2,3,4].map(n=>process.env['GEMINI_API_KEY_'+n]).filter(Boolean),names=spawnSync('agy',['models'],{encoding:'utf8',env:{...process.env,GEMINI_API_KEY:keys[0]}}).stdout.split('\n').map(l=>l.split('\t')[0].trim()).filter(l=>/^gemini-/.test(l));
const best=new Map();for(const n of names){const f=n.replace(/-(xhigh|high|medium|low)$/,'');if(!best.has(f)||/-high$/.test(n))best.set(f,n)}
for(const m of best.values()){const d=fs.mkdtempSync(path.join(os.tmpdir(),'p-'));fs.writeFileSync(path.join(d,'a.py'),'def f(t):\n    return t * 2\n');const t0=Date.now();
const r=spawnSync('agy',['--output-format','json','--model',m,'--mode','accept-edits','-p','In a.py of this folder, make f return t * 3 and add a comment that says why. Use your file tools. Then say done.'],{cwd:d,encoding:'utf8',timeout:240000,env:{PATH:process.env.PATH,HOME:process.env.HOME,GEMINI_API_KEY:keys[0]}});
const all=(r.stdout||'')+(r.stderr||'');console.log('MODEL',m,'exit',r.status,Math.round((Date.now()-t0)/1000)+'s',/\* 3/.test(fs.readFileSync(path.join(d,'a.py'),'utf8'))?'WORKS':'no',/limit: 0/.test(all)?'limit 0':'',r.status?all.slice(0,160).replace(/\s+/g,' '):'')}
