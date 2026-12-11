const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+require('path').resolve(__dirname,'..','video.html'));await p.evaluate(()=>window.READY);
const d=await p.evaluate(()=>({total:TOTAL,scenes:SCENES_META,cues:CUES}));fs.writeFileSync('build/timeline.json',JSON.stringify(d));console.log(d.total,d.cues.length);
console.log([...new Set(d.cues.map(c=>c.n))].join(','));await b.close()})();
