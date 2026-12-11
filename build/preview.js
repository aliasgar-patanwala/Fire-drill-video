const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.goto('file://'+require('path').resolve(__dirname,'..','video.html'));await p.evaluate(()=>window.READY);
const info=await p.evaluate(()=>({total:TOTAL,scenes:SCENES_META.length,cues:CUES.length}));console.log(JSON.stringify(info));
const out=process.argv[2];const times=process.argv.slice(3).map(Number);
for(const t of times){await p.evaluate(t=>seek(t),t);await p.screenshot({path:`${out}/f_${t.toFixed(1)}.jpg`,quality:70,type:'jpeg'});}
console.log('errors',errs);await b.close()})();
