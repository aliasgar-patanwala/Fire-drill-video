// node build/render.js <workers> [maxSeconds]
const {chromium}=require('playwright');const {spawn}=require('child_process');const fs=require('fs');
const FPS=30;
async function worker(id,f0,f1){const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
 await p.goto('file://'+require('path').resolve(__dirname,'..','video.html'));await p.evaluate(()=>window.READY);
 const ff=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-r',String(FPS),`build/seg${id}.mp4`],{stdio:['pipe','inherit','inherit']});
 for(let f=f0;f<f1;f++){await p.evaluate(t=>seek(t),f/FPS);const buf=await p.screenshot({type:'jpeg',quality:94});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
  if(f%300==0)console.log(`w${id} ${f}/${f1}`)}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close()}
(async()=>{const W=+process.argv[2]||4;const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+require('path').resolve(__dirname,'..','video.html'));
 let total=await p.evaluate(()=>TOTAL);await b.close();if(process.argv[3])total=Math.min(total,+process.argv[3]);
 const F=Math.round(total*FPS),per=Math.ceil(F/W);const jobs=[];for(let i=0;i<W;i++)jobs.push(worker(i,i*per,Math.min(F,(i+1)*per)));await Promise.all(jobs);
 fs.writeFileSync('build/segs.txt',Array.from({length:W},(_,i)=>`file 'seg${i}.mp4'`).join('\n'));console.log('done',F)})();
