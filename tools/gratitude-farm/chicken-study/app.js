'use strict';
const canvas=document.querySelector('#yard'),ctx=canvas.getContext('2d'),detail=document.querySelector('#detail'),zoom=detail.getContext('2d'),status=document.querySelector('#status'),images={},keys=new Set();
const W=384,H=240,points=[[120,130],[184,162],[248,130],[184,98]],directions={ArrowUp:[-2,-1,'NW'],ArrowRight:[2,-1,'NE'],ArrowDown:[2,1,'SE'],ArrowLeft:[-2,1,'SW']};
const state={ready:false,paused:false,guides:false,x:120,y:130,facing:'SW',mode:'roam',action:'idle',pose:1,distance:0,clock:0,rest:1,waypoint:1,route:[],peckAt:0};
const observed=new Set(),ground=[];let previous=0;
ctx.imageSmoothingEnabled=zoom.imageSmoothingEnabled=false;
function facing(){return {view:state.facing[0]==='N'?'back':'front',flip:state.facing[1]==='E'};}
function choosePose(){const family=DATA.cycles[facing().view];if(state.action==='walk')return family.walk[Math.floor(state.distance/DATA.motion.pixelsPerPose)%family.walk.length];if(state.action==='peck'){const t=state.clock-state.peckAt;if(t<.15||t>.95)return family.idle[0];return family.peck[Math.min(family.peck.length-1,Math.floor((t-.15)/.8*family.peck.length))];}return family.idle[0];}
function sync(){document.querySelector('#pause').textContent=state.paused?'Resume':'Pause';for(const b of document.querySelectorAll('[data-mode]'))b.setAttribute('aria-pressed',String(b.dataset.mode===state.mode));document.querySelector('#guide').setAttribute('aria-pressed',String(state.guides));}
function pathTo(x,y){const dx=x-state.x,dy=y-state.y,a=dx/4+dy/2,b=dy/2-dx/4,mid={x:state.x+a*2,y:state.y+a};return [mid,{x,y}].filter((p,i)=>i?Math.hypot(p.x-mid.x,p.y-mid.y)>.1:Math.hypot(p.x-state.x,p.y-state.y)>.1);}
function reset(){Object.assign(state,{x:120,y:130,facing:'SW',mode:'roam',action:'idle',pose:1,distance:0,clock:0,rest:1,waypoint:1,route:[],peckAt:0,paused:false});keys.clear();observed.clear();previous=0;sync();}
function setMode(mode){state.mode=mode;state.route=[];keys.clear();state.action=mode==='peck'?'peck':'idle';state.peckAt=state.clock;state.rest=mode==='roam'?0:Infinity;if(mode==='roam')state.route=pathTo(...points[state.waypoint]);sync();}
function update(dt){
 if(!state.ready||state.paused)return;state.clock+=dt;const key=[...keys].at(-1);let dx=0,dy=0,budget=DATA.motion.pixelsPerPose*DATA.motion.posesPerSecond*dt;
 if(key){[dx,dy,state.facing]=directions[key];if(state.mode!=='manual'){state.mode='manual';sync();}state.route=[];}
 else if(!state.route.length&&state.mode==='roam'){
  state.rest-=dt;
  if(state.rest<=0){state.route=pathTo(...points[state.waypoint]);state.waypoint=(state.waypoint+1)%points.length;}
  else{state.action=state.rest<1.12?'peck':'idle';if(state.action==='peck'&&state.clock-state.peckAt>1.2)state.peckAt=state.clock;return;}
 }
 if(!key&&state.route.length){dx=state.route[0].x-state.x;dy=state.route[0].y-state.y;}
 const length=Math.hypot(dx,dy);
 if(length>.01){
  const travel=key?budget:Math.min(budget,length),nx=state.x+dx/length*travel,ny=state.y+dy/length*travel;
  if(nx>=25&&nx<=W-25&&ny>=45&&ny<=H-25){state.x=nx;state.y=ny;state.distance+=travel;state.action='walk';state.facing=(dy<0?'N':'S')+(dx>0?'E':'W');}
  else{state.route=[];state.action='idle';}
  if(!key&&length<=travel+.001){state.route.shift();if(!state.route.length){state.rest=1.5;state.action='idle';state.peckAt=state.clock+.35;}}
 }else{state.action=state.mode==='peck'?'peck':'idle';if(state.mode==='peck'&&state.clock-state.peckAt>1.3)state.peckAt=state.clock;}
}
function groundPlane(){
 ctx.fillStyle='#73836a';ctx.fillRect(0,0,W,H);
 // Small fixed ground marks make foot contact and travel easy to compare.
 for(let y=20;y<H;y+=18)for(let x=8;x<W;x+=24){const offset=(y/18%2)*8;ctx.fillStyle=((x+y)%5===0)?'#6b7c62':'#78886e';ctx.fillRect(Math.round(x+offset),y,2,1);}
 if(state.guides){ctx.strokeStyle='#bac6aa55';ctx.lineWidth=1;for(let y=-120;y<360;y+=24){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W,y+W/2);ctx.stroke();ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W,y-W/2);ctx.stroke();}}
}
function sprite(target,key,x,y,scale=1,guides=false){const f=DATA.frames[key],im=images[key],flip=facing().flip;target.save();target.translate(Math.round(x),Math.round(y));if(flip)target.scale(-1,1);target.scale(scale,scale);target.drawImage(im,-f.anchor[0],-f.anchor[1]);target.restore();if(guides){target.strokeStyle='#e3dac2';target.lineWidth=1;target.beginPath();target.moveTo(Math.round(x)-7,Math.round(y)+.5);target.lineTo(Math.round(x)+7,Math.round(y)+.5);target.moveTo(Math.round(x)+.5,Math.round(y)-3);target.lineTo(Math.round(x)+.5,Math.round(y)+4);target.stroke();}}
function render(now){
 const dt=previous?Math.min(.04,(now-previous)/1000):0;previous=now;update(dt);groundPlane();
 if(state.ready){state.pose=choosePose();observed.add(state.pose);ctx.fillStyle='#243b2c38';ctx.beginPath();ctx.ellipse(Math.round(state.x),Math.round(state.y)+1,5,1.6,0,0,Math.PI*2);ctx.fill();sprite(ctx,state.pose,state.x,state.y,1,state.guides);zoom.fillStyle='#73836a';zoom.fillRect(0,0,96,96);zoom.fillStyle='#243b2c38';zoom.beginPath();zoom.ellipse(48,78,15,4,0,0,Math.PI*2);zoom.fill();sprite(zoom,state.pose,48,76,3,state.guides);status.textContent=(state.paused?'Paused':{walk:'Walking',peck:'Pecking',idle:'Resting'}[state.action])+' · '+({'NW':'back left','NE':'back right','SW':'front left','SE':'front right'}[state.facing]);}
 requestAnimationFrame(render);
}
document.querySelector('#pause').onclick=()=>{state.paused=!state.paused;keys.clear();sync();};document.querySelector('#reset').onclick=reset;document.querySelector('#guide').onclick=()=>{state.guides=!state.guides;sync();};
for(const b of document.querySelectorAll('[data-mode]'))b.onclick=()=>setMode(b.dataset.mode);
for(const b of document.querySelectorAll('[data-face]'))b.onclick=()=>{setMode('idle');state.facing=b.dataset.face;};
canvas.onclick=e=>{if(!state.ready)return;const r=canvas.getBoundingClientRect(),x=(e.clientX-r.left)*W/r.width,y=(e.clientY-r.top)*H/r.height;if(x<25||x>W-25||y<45||y>H-25)return;state.route=pathTo(x,y);state.mode='manual';state.paused=false;keys.clear();sync();canvas.focus();};
document.addEventListener('keydown',e=>{if(!directions[e.key]||e.target.closest('button,video'))return;e.preventDefault();keys.delete(e.key);keys.add(e.key);});document.addEventListener('keyup',e=>keys.delete(e.key));window.addEventListener('blur',()=>keys.clear());
const reference=document.querySelector('#reference'),referenceButton=document.querySelector('#play-reference');
reference.src=DATA.referenceVideo;reference.muted=true;reference.onloadedmetadata=()=>{reference.currentTime=DATA.reference.start;};reference.ontimeupdate=()=>{if(reference.currentTime>=DATA.reference.end)reference.currentTime=DATA.reference.start;};referenceButton.onclick=()=>{if(reference.paused){reference.play();referenceButton.textContent='Pause reference';}else{reference.pause();referenceButton.textContent='Play reference';}};
Promise.all(Object.entries(DATA.images).map(([k,src])=>new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>{images[k]=im;resolve();};im.onerror=reject;im.src=src;}))).then(()=>{state.ready=true;reset();}).catch(()=>status.textContent='A source frame could not load.');
function fit(){const room=canvas.parentElement.clientWidth,scale=room>=W?Math.floor(room/W):room/W;canvas.style.width=(W*scale)+'px';}window.addEventListener('resize',fit);fit();
window.ChickenStudy={status:()=>({...state,route:state.route.map(p=>({...p})),observed:[...observed],nativePixels:true,silent:true}),reset};
requestAnimationFrame(render);
