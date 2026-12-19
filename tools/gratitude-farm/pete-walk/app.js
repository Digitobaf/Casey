'use strict';
const $=s=>document.querySelector(s),reference=$('#reference').getContext('2d'),candidate=$('#candidate').getContext('2d'),IM={},clips={};
reference.imageSmoothingEnabled=candidate.imageSmoothingEnabled=false;
let ready=false,playing=true,position=0,last=0,clipName='front',speed=1,lastFrame=-1,groundFrame=0;
const events=[];
function bytes(s){const raw=atob(s),out=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)out[i]=raw.charCodeAt(i);return out;}
function once(target,event){return new Promise((resolve,reject)=>{function clean(){target.removeEventListener(event,yes);target.removeEventListener('error',no);}function yes(){clean();resolve();}function no(){clean();reject(Error('The supplied recording could not be decoded.'));}target.addEventListener(event,yes,{once:true});target.addEventListener('error',no,{once:true});});}
async function prepare(){
 await Promise.all(Object.entries(DATA.images).map(([key,src])=>new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>{IM[key]=im;resolve();};im.onerror=()=>reject(Error('An original sprite could not load.'));im.src=src;})));
 const raw=bytes(DATA.recording.split(',')[1]),url=URL.createObjectURL(new Blob([raw],{type:'video/mp4'})),reader=document.createElement('video');reader.muted=true;reader.preload='auto';reader.src=url;
 try{
  const loaded=once(reader,'loadeddata');reader.load();await loaded;
  for(const [name,info]of Object.entries(DATA.clips)){
   const captured=[];
   for(let i=0;i<info.count;i++){
    const seeked=once(reader,'seeked');reader.currentTime=info.start+i/DATA.fps;await seeked;
    const frame=document.createElement('canvas');frame.width=320;frame.height=240;frame.getContext('2d').drawImage(reader,0,0,320,240);captured.push(frame);
    $('#detail').textContent='Preparing '+info.label.toLowerCase()+': '+(i+1)+' / '+info.count+' frames';
   }
   clips[name]=captured;
  }
 }finally{reader.pause();reader.removeAttribute('src');reader.load();URL.revokeObjectURL(url);}
 ready=true;events.push('local_recording_and_native_pngs_ready');for(const node of document.querySelectorAll('button,select,input[type=range]'))node.disabled=false;$('#detail').textContent='Ready. Compare at 100%, then pause or slow down to inspect the step.';last=0;draw();
}
function setClip(name){clipName=name;position=0;groundFrame=0;last=0;lastFrame=-1;$('#timeline').max=DATA.clips[name].count-1;draw();}
function pause(){playing=false;$('#play').textContent='Play';}
function step(amount){pause();const count=DATA.clips[clipName].count;position=(Math.floor(position)+amount+count)%count;groundFrame=position;lastFrame=-1;draw();}
function marker(ctx,x,y){ctx.save();ctx.strokeStyle='#ffdf6a';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(x-5,y+.5);ctx.lineTo(x+6,y+.5);ctx.moveTo(x+.5,y-4);ctx.lineTo(x+.5,y+5);ctx.stroke();ctx.restore();}
function draw(){
 if(!ready)return;
 const info=DATA.clips[clipName],index=Math.min(info.count-1,Math.floor(position)),pose=info.order[Math.floor(index/info.framesPerPose)],f=DATA.frames[info.direction][pose];
 reference.drawImage(clips[clipName][index],0,0);
 const [gx,gy]=info.groundPerFrame,ox=((groundFrame*gx)%32+32)%32,oy=((groundFrame*gy)%32+32)%32;
 candidate.fillStyle='#597c39';candidate.fillRect(0,0,320,240);
 candidate.strokeStyle='#6a8b46';candidate.lineWidth=1;candidate.beginPath();for(let x=ox-32;x<352;x+=32){candidate.moveTo(Math.round(x)+.5,0);candidate.lineTo(Math.round(x)+.5,240);}for(let y=oy-32;y<272;y+=32){candidate.moveTo(0,Math.round(y)+.5);candidate.lineTo(320,Math.round(y)+.5);}candidate.stroke();
 const [x,y]=info.anchor;candidate.fillStyle='rgba(20,31,16,.25)';candidate.beginPath();candidate.ellipse(x,y-3,10,3,0,0,Math.PI*2);candidate.fill();
 if($('#marker').checked){marker(reference,x,y);marker(candidate,x,y);}
 candidate.save();candidate.translate(x,y);if(info.flip)candidate.scale(-1,1);candidate.imageSmoothingEnabled=true;candidate.drawImage(IM[f.key],-f.anchor[0],-f.anchor[1],...f.size);candidate.restore();
 $('#timeline').value=index;$('#counter').textContent=(index+1)+' / '+info.count+' · pose '+(pose+1)+' / 8';lastFrame=index;
}
function tick(now){
 if(ready&&playing){if(last){const delta=Math.min((now-last)/1000,.1)*DATA.fps*speed;position=(position+delta)%DATA.clips[clipName].count;groundFrame+=delta;}if(Math.floor(position)!==lastFrame)draw();}last=now;requestAnimationFrame(tick);
}
$('#clip').onchange=e=>setClip(e.target.value);$('#play').onclick=()=>{playing=!playing;$('#play').textContent=playing?'Pause':'Play';last=0;};$('#previous').onclick=()=>step(-1);$('#next').onclick=()=>step(1);$('#speed').onchange=e=>{speed=Number(e.target.value);last=0;};$('#marker').onchange=draw;$('#timeline').oninput=e=>{pause();position=Number(e.target.value);groundFrame=position;draw();};
addEventListener('visibilitychange',()=>{last=0;});
function fit(){for(const el of document.querySelectorAll('canvas')){const available=el.parentElement.clientWidth;el.style.width=(available>=320?Math.floor(available/320)*320:available)+'px';}}
addEventListener('resize',fit);fit();
window.PeteWalk={status:()=>({ready,playing,clip:clipName,frame:Math.floor(position),pose:DATA.clips[clipName].order[Math.floor(Math.floor(position)/DATA.clips[clipName].framesPerPose)],speed,frames:Object.fromEntries(Object.entries(clips).map(([k,v])=>[k,v.length])),events:[...events]}),setClip,step};
prepare().catch(e=>{$('#detail').textContent=e.message+' Rebuild using the original local ZIP and MP4.';events.push('error:'+e.message);});requestAnimationFrame(tick);
