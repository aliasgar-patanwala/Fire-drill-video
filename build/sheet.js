// screenshot each scene at a few points, montage into contact sheets
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+require('path').resolve(__dirname,'..','video.html'));await p.evaluate(()=>window.READY);
const sc=await p.evaluate(()=>SCENES_META);const out=process.argv[2];const fr=(process.argv[3]||'0.95').split(',').map(Number);
const from=+(process.argv[4]||0),to=+(process.argv[5]||sc.length);
let k=0;for(let i=from;i<Math.min(to,sc.length);i++){for(const f of fr){const t=sc[i].start+sc[i].dur*f;await p.evaluate(t=>seek(t),t);await p.screenshot({path:`${out}/s${String(k++).padStart(3,'0')}.jpg`,quality:60,type:'jpeg'})}}
await b.close()})();
