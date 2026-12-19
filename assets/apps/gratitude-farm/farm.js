/* Reviewed standalone farm, with checksum-named local media and an isolated desktop bridge. */
(async()=>{
 const response=await fetch('/assets/apps/gratitude-farm/data.json',{cache:'no-store'});if(!response.ok)throw Error('Farm configuration could not load.');const DATA=await response.json(),FARM_MEDIA=new Map();
 await Promise.all(DATA.caseyMedia.map(async r=>{const url='/'+r.path,reply=await fetch(url);if(!reply.ok)throw Error('A local farm asset could not load.');const bytes=new Uint8Array(await reply.arrayBuffer());if(bytes.length!==r.bytes)throw Error('A local farm asset is incomplete.');FARM_MEDIA.set(url,bytes);}));
'use strict';
const W=384,H=288,canvas=document.querySelector('#screen'),g=canvas.getContext('2d',{alpha:false});
const video=document.querySelector('#title-video'),input=document.querySelector('#joy');
const start=document.querySelector('#start'),help=document.querySelector('#help'),IM={};
const STORE='hmGratitudeOutdoorMockup.v1',walkArea=[[141,127],[175,110],[192,92],[212,99],[224,120],[255,129],[293,138],[296,164],[270,181],[269,222],[235,235],[173,235],[169,195],[180,171],[162,150]];
const farmer={x:187,y:164,dx:-1,dy:1,distance:0,frame:0,moving:false,facing:'SW',flip:false};
const animals=[{id:'cow',key:'cow_a',x:243,y:143,anchor:[26,56],radius:19,approach:[221,146],sound:'cow_moo'},
 {id:'sheep',key:'sheep_a',x:212,y:190,anchor:[16,31],radius:12,approach:[190,191],sound:'sheep_baa'},
 {id:'hen',key:'hen_a',x:241,y:199,anchor:[9,21],radius:7,approach:[225,215],sound:'chicken_cluck'},
 {id:'hen2',key:'hen_c',x:263,y:201,anchor:[9,21],radius:7,approach:[245,217],sound:'chicken_cluck'}];
if(DATA.images.dog)animals.push({id:'dog',key:'dog',x:136,y:140,radius:10,approach:[154,148]});
if(DATA.images.horse)animals.push({id:'horse',key:'horse',x:205,y:97,anchor:[28,44],radius:18,approach:[184,123]});
let phase='loading',ready=false,muted=false,engine=null,FONT,route=[],pendingAnimal=null,reaction=null,care=null,last=0,titleAt=0,joyIndex=0;
let joys=['','',''],videoURL=null,videoReady=false,videoFailure='',titleBytes=null,titleProfile=DATA.titleProfile||null,titleMusic=null,titleAudioLoading=null,titlePlayback=false,titleSeen=false,videoFrameHandle=null;
const keys=new Set(),events=[];let titleStarting=false;
try{const s=JSON.parse(localStorage.getItem(STORE));if(Array.isArray(s?.joys))joys=joys.map((_,i)=>typeof s.joys[i]==='string'?s.joys[i].slice(0,120):'');muted=s?.muted===true;}catch{}
g.imageSmoothingEnabled=false;
function decode64(s){const bytes=FARM_MEDIA.get(s);if(!bytes)throw Error('A local farm asset is unavailable.');return bytes.slice();}
function remember(){try{localStorage.setItem(STORE,JSON.stringify({joys,muted}));}catch{}}
function plain(s){return String(s).replace(/[‘’]/g,"'").replace(/[“”]/g,'"').replace(/[–—]/g,'-');}
function text(s,x,y){for(const ch of plain(s)){const cell=(DATA.charmap[ch]||DATA.charmap['?']).cell;if(ch!==' ')g.drawImage(FONT,...cell,Math.round(x),Math.round(y),8,12);x+=8;}}
function wrap(s,width=44){const out=[];let line='';for(const word of plain(s).split(/\s+/)){if((line.length?line.length+1:0)+word.length>width){out.push(line);line='';}for(const c of (line?' ':'')+word){line+=c;if(line.length===width){out.push(line);line='';}}}if(line||!out.length)out.push(line);return out;}
function font(){const c=document.createElement('canvas');c.width=c.height=256;const ctx=c.getContext('2d'),px=ctx.createImageData(256,256),indices=decode64(DATA.fontIndices);for(let i=0;i<indices.length;i++){const n=indices[i],p=DATA.fontPalette[n],o=i*4;px.data[o]=p[0];px.data[o+1]=p[1];px.data[o+2]=p[2];px.data[o+3]=n===1||n===2?0:255;}ctx.putImageData(px,0,0);return c;}
function dialogue(rows){g.fillStyle='#6a5737';g.fillRect(7,237,370,46);g.fillStyle='#fff3d0';g.fillRect(8,238,368,44);g.fillStyle='#f5d7a7';g.fillRect(10,240,364,40);rows.slice(0,2).forEach((s,i)=>text(s,15,244+i*15));}
class Sound{
 constructor(){const AC=window.AudioContext||window.webkitAudioContext;this.ctx=AC?new AC():null;this.buffers={};this.events=[];this.record=this.ctx?.createMediaStreamDestination();if(!this.ctx){this.loading=Promise.resolve();return;}this.gain=this.ctx.createGain();this.gain.gain.value=muted?0:.5;this.gain.connect(this.ctx.destination);this.gain.connect(this.record);this.loading=Promise.all(Object.entries(DATA.audio).map(async([key,uri])=>{const bytes=decode64(uri.split(',')[1]);this.buffers[key]=await this.ctx.decodeAudioData(bytes.buffer);}));this.loading.catch(()=>setHelp('A supplied animal sound could not be decoded.'));}
 wake(){this.ctx?.resume().catch(()=>{});}
 async title(bytes){if(!this.ctx)throw Error('Web Audio is unavailable');if(!titleAudioLoading)titleAudioLoading=this.ctx.decodeAudioData(bytes.slice(0));return titleAudioLoading;}
 play(key,volume=.6){if(!this.ctx||!this.buffers[key])return;const src=this.ctx.createBufferSource(),gain=this.ctx.createGain();src.buffer=this.buffers[key];gain.gain.value=volume;src.connect(gain);gain.connect(this.gain);src.start();src.onended=()=>{src.disconnect();gain.disconnect();};this.events.push(key);}
 mute(){if(this.ctx)this.gain.gain.setTargetAtTime(muted?0:.5,this.ctx.currentTime,.025);}
}
function sound(){if(!engine)engine=new Sound();engine.wake();return engine;}
function setHelp(s){help.textContent=s;canvas.setAttribute('aria-label',s);}
function assetStatus(){const missing=[];if(!videoReady)missing.push(videoFailure||'Full original title recording is not in the supplied lean pack. The title below is a still preview, without substitute music.');if(!IM.dog||!IM.horse)missing.push('Original dog and horse sprites are also absent from the supplied ZIPs.');document.querySelector('#asset-status').textContent=missing.join(' ');}
function mediaWaiting(){return !!titleProfile&&((!videoReady&&!videoFailure)||(DATA.gameplayVideo&&!IM.dog&&!events.some(e=>e.dog==='unavailable'))||(brushLoading&&!engine?.buffers.brush_recorded&&!events.some(e=>e.brushAudio==='unavailable')));}
function refreshStart(){if(phase!=='title')return;const waiting=mediaWaiting();start.disabled=waiting||titleStarting;start.textContent=waiting?'Preparing recordings…':titlePlayback?'Enter farm':'Start title';}
function phaseTo(value){phase=value;care=null;reaction=null;route=[];farmer.moving=false;keys.clear();pendingAnimal=null;input.hidden=value!=='farm';start.disabled=false;start.textContent=value==='farm'?'Log joy':titlePlayback?'Enter farm':'Start title';events.push({phase:value,at:performance.now()});if(value==='farm'){stopTitleMusic();titlePlayback=false;input.value=joys[joyIndex];video.pause();video.hidden=true;video.classList.remove('visible');setHelp('Click open ground or use the four arrow keys to walk. Click an animal to visit. Click the dialogue to write a joy.');}else{input.blur();input.hidden=true;setHelp(videoReady?'Press Enter to start the original title recording. Enter farm opens the outdoor mockup.':'Original title still preview. Enter farm opens the outdoor mockup.');}}
function stopTitleMusic(){if(titleMusic){try{titleMusic.stop();}catch{}titleMusic.disconnect();titleMusic=null;}}
function guardTitleFrame(){
 if(phase!=='title'||!videoReady)return;
 if(titleProfile&&titlePlayback&&video.currentTime>=titleProfile.videoLoopEnd){video.currentTime=titleProfile.videoLoopStart;}
 if(video.requestVideoFrameCallback)videoFrameHandle=video.requestVideoFrameCallback(guardTitleFrame);
}
async function playTitle(){
 const audio=sound();if(titleStarting)return;if(mediaWaiting()){setHelp('Preparing the original recordings and sprites.');return;}if(!videoReady){enterFarm();return;}if(titlePlayback){enterFarm();return;}
 const profile=titleProfile,offset=titleSeen&&profile?profile.videoLoopStart:0;titleStarting=true;start.disabled=true;
 try{
  if(profile){const buffer=await audio.title(titleBytes);if(phase!=='title')return;stopTitleMusic();titleMusic=audio.ctx.createBufferSource();titleMusic.buffer=buffer;titleMusic.loop=true;titleMusic.loopStart=profile.loopStart;titleMusic.loopEnd=profile.loopEnd;titleMusic.connect(audio.gain);video.muted=true;video.currentTime=offset;await video.play();titleMusic.start(0,offset);audio.events.push('original_title_recording');}
  else{video.muted=muted;video.currentTime=0;await video.play();}
  titlePlayback=true;titleSeen=true;video.hidden=false;video.classList.add('visible');start.textContent='Enter farm';
  if(videoFrameHandle!==null&&video.cancelVideoFrameCallback)video.cancelVideoFrameCallback(videoFrameHandle);
  guardTitleFrame();setHelp('Original title recording and its original music. Press Enter to enter the farm.');
 }catch{stopTitleMusic();video.muted=muted;video.hidden=false;try{await video.play();titlePlayback=true;start.textContent='Enter farm';guardTitleFrame();}catch{setHelp('Click Start title to play the original recording.');}}finally{titleStarting=false;refreshStart();}
}
function showTitle(){stopTitleMusic();titlePlayback=false;video.pause();titleAt=performance.now();phaseTo('title');if(videoReady){video.currentTime=titleProfile?titleProfile.videoLoopStart:0;video.hidden=false;video.classList.add('visible');}refreshStart();}
function pointInside(x,y){let inside=false;for(let i=0,j=walkArea.length-1;i<walkArea.length;j=i++){const a=walkArea[i],b=walkArea[j];if((a[1]>y)!==(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])inside=!inside;}return inside;}
function allowed(x,y){return pointInside(x,y)&&!animals.some(a=>Math.pow((x-a.x)/(a.radius+3),2)+Math.pow((y-a.y)/(a.radius*.55+3),2)<1);}
const step=3;
function pathTo(x,y){
 if(!allowed(x,y))return[];
 const origin={x:farmer.x,y:farmer.y},project=(u,v)=>({x:origin.x+(u-v)*step,y:origin.y+(u+v)*step/2}),dx=x-origin.x,dy=y-origin.y,tx=Math.round(dx/(2*step)+dy/step),ty=Math.round(dy/step-dx/(2*step)),key=(u,v,d)=>u+','+v+','+d;
 const open=[{u:0,v:0,dir:-1,cost:0,score:Math.max(0,Math.abs(tx)+Math.abs(ty)-2)}],best=new Map([['0,0,-1',0]]),parent=new Map(),directions=[[1,0],[-1,0],[0,1],[0,-1]];let end=null,seen=0;
 while(open.length&&seen++<20000){
  open.sort((a,b)=>a.score-b.score||b.cost-a.cost);const a=open.shift(),ak=key(a.u,a.v,a.dir);if(a.cost!==best.get(ak))continue;
  const here=project(a.u,a.v);if(Math.hypot(here.x-x,here.y-y)<=step){end=ak;break;}
  for(let d=0;d<directions.length;d++){
   const [du,dv]=directions[d];
   const u=a.u+du,v=a.v+dv,p=project(u,v),middle=project(a.u+du/2,a.v+dv/2);if(!allowed(p.x,p.y)||!allowed(middle.x,middle.y))continue;
   const nk=key(u,v,d),cost=a.cost+1+(a.dir<0||a.dir===d?0:2);if(cost>=(best.get(nk)??Infinity))continue;best.set(nk,cost);parent.set(nk,ak);open.push({u,v,dir:d,cost,score:cost+Math.max(0,Math.abs(u-tx)+Math.abs(v-ty)-2)});
  }
 }
 if(!end)return[];const out=[];while(end!=='0,0,-1'){const [u,v]=end.split(',').map(Number);out.push(project(u,v));end=parent.get(end);if(!end)return[];}
 return smoothPath(out.reverse(),origin);
}
function smoothPath(points,origin){const result=[];let previous=origin;for(let i=0;i<points.length;i++){const p=points[i],next=points[i+1];if(!next||Math.abs((p.x-previous.x)*(next.y-p.y)-(p.y-previous.y)*(next.x-p.x))>.001)result.push(p);previous=p;}return result;}
function visit(a){care=null;const target=a.approach||[a.x-a.radius-9,a.y+10];if(Math.hypot(farmer.x-target[0],farmer.y-target[1])<=step){route=[];pendingAnimal=null;input.blur();greet(a);return;}const result=pathTo(...target);if(!result.length){setHelp('That approach is blocked. Try a nearby patch of ground.');return;}route=result;pendingAnimal=a;input.blur();}
function greet(a){if(['cow','sheep'].includes(a.id)){care={animal:a,at:performance.now(),frame:0};engine?.play('brush_recorded',.55);farmer.facing=a.x>farmer.x?'NE':'NW';farmer.flip=a.x>farmer.x;setHelp('Brushing the '+a.id+'.');return;}finishCare(a);}
function finishCare(a){reaction={animal:a,at:performance.now()};engine?.play(a.sound);setHelp('A little company for '+(a.id==='hen2'?'the hens':'the '+a.id)+'.');}
function walk(dt){
 farmer.moving=false;const arrow=[...keys].filter(k=>DATA.motion.directions[k]).at(-1),manual=!!arrow;
 if(care){if(manual)care=null;else return;}
 if(manual){route=[];pendingAnimal=null;}
 let remaining=DATA.motion.speed*dt;
 while(remaining>0){
  let dx=0,dy=0;if(manual)[dx,dy]=DATA.motion.directions[arrow];else if(route.length){dx=route[0].x-farmer.x;dy=route[0].y-farmer.y;}else break;
  const distance=Math.hypot(dx,dy);if(distance<.0001){route.shift();continue;}
  const amount=manual?remaining:Math.min(remaining,distance),nx=farmer.x+dx/distance*amount,ny=farmer.y+dy/distance*amount;
  if(!allowed(nx,ny)||!allowed((farmer.x+nx)/2,(farmer.y+ny)/2)){route=[];pendingAnimal=null;break;}
  farmer.x=nx;farmer.y=ny;farmer.dx=dx;farmer.dy=dy;farmer.distance+=amount;farmer.moving=true;updateFacing(dx,dy);remaining-=amount;
  if(manual)break;if(distance<=amount+.0001)route.shift();else break;
 }
 if(!route.length&&!manual&&pendingAnimal){const a=pendingAnimal;pendingAnimal=null;greet(a);}
}
function actor(key,anchor,x,y,flip=false){const im=IM[key];if(!im)return;anchor=anchor||[Math.floor(im.width/2),im.height-1];g.save();g.translate(Math.round(x),Math.round(y));if(flip)g.scale(-1,1);g.drawImage(im,-anchor[0],-anchor[1]);g.restore();}
function updateFacing(dx,dy){farmer.flip=dx>0;farmer.facing=dy<0?(farmer.flip?'NE':'NW'):(farmer.flip?'SE':'SW');}
function drawFarmer(){
 const back=['NE','NW'].includes(farmer.facing);let f,flip=farmer.flip;
 if(care){const elapsed=(performance.now()-care.at)/1000;if(elapsed>=1.2){const animal=care.animal;care=null;finishCare(animal);f=DATA.idleUp;}else{const t=elapsed%.6;care.frame=t<.2?0:t<.3?1:2;f=DATA.brush[care.frame];flip=care.animal.x>farmer.x;}}
 else if(farmer.moving){const cycle=back?DATA.walk.up:DATA.walk.down;farmer.frame=Math.floor(farmer.distance/DATA.motion.pixelsPerPose)%cycle.length;f=cycle[farmer.frame];}
 else{farmer.frame=0;f=back?DATA.idleUp:DATA.idleDown;}
 g.fillStyle='rgba(40,37,19,.16)';g.beginPath();g.ellipse(Math.round(farmer.x),Math.round(farmer.y)-3,9,2.5,0,0,Math.PI*2);g.fill();
 const im=IM[f.key],size=f.draw_size||[im.width,im.height];g.save();g.translate(Math.round(farmer.x),Math.round(farmer.y));if(flip)g.scale(-1,1);g.imageSmoothingEnabled=true;g.drawImage(im,-f.anchor_feet[0],-f.anchor_feet[1],...size);g.restore();
}
function drawFarm(now){g.drawImage(IM.farm,0,0,W,H);for(const a of animals)if(['dog','horse'].includes(a.id)){g.fillStyle='rgba(40,37,19,.13)';g.beginPath();g.ellipse(a.x,a.y-1,a.id==='horse'?16:10,a.id==='horse'?3.5:2.5,0,0,Math.PI*2);g.fill();}const things=animals.map(a=>({y:a.y,paint:()=>actor(a.key,a.anchor,a.x,a.y)}));things.push({y:farmer.y,paint:drawFarmer});things.sort((a,b)=>a.y-b.y).forEach(a=>a.paint());
 if(reaction){const age=(now-reaction.at)/1000;if(age<1.7){g.globalAlpha=Math.min(1,(1.7-age)*2);actor('heart',[4,8],reaction.animal.x,reaction.animal.y-(IM[reaction.animal.key]?.height||32)-age*9);g.globalAlpha=1;}else reaction=null;}
 g.fillStyle='#826f3d';g.fillRect(295,7,82,32);g.fillStyle='#f1db9b';g.fillRect(296,8,80,30);text('1 Mon',321,9);text('AM 6:00',303,23);
 const writing=document.activeElement===input;const rows=wrap(input.value||'What made today a little brighter?');dialogue(writing?[`Joy ${joyIndex+1} of 3`,rows.at(-1)||'']:[`Joy ${joyIndex+1} of 3`,rows[0]]);
 if(writing&&Math.floor(now/500)%2===0){const t=rows.at(-1)||'';g.fillStyle='#49351e';g.fillRect(Math.min(365,15+t.length*8),260,1,10);}}
function render(now){const dt=last?Math.min(.04,(now-last)/1000):0;last=now;g.fillStyle='#000';g.fillRect(0,0,W,H);if(ready){if(phase==='title'){g.drawImage(IM.title,0,0,W,H);const t=Math.min(1,(now-titleAt)/600);if(t<1){g.fillStyle=`rgba(0,0,0,${1-t})`;g.fillRect(0,0,W,H);}}else{walk(dt);drawFarm(now);}}requestAnimationFrame(render);}
function enterFarm(){sound();phaseTo('farm');canvas.focus();}
function logJoy(){if(!input.value.trim()){input.focus();setHelp('Write a joy in the dialogue, then press Enter.');return;}joys[joyIndex]=input.value.trim();remember();engine?.play('menu_select');visit(animals[joyIndex]);joyIndex=(joyIndex+1)%3;input.value=joys[joyIndex];setHelp('Joy saved in this mockup. Visiting the animal.');}
function fit(){const available=Math.min((innerWidth-28)/W,(innerHeight-165)/H),scale=available>=1?Math.floor(available):Math.max(.25,available);const box=document.querySelector('.display');box.style.width=W*scale+'px';box.style.height=H*scale+'px';}
function once(target,event){return new Promise((resolve,reject)=>{const ok=()=>{cleanup();resolve();},no=()=>{cleanup();reject(Error('Video decoding failed'));},cleanup=()=>{target.removeEventListener(event,ok);target.removeEventListener('error',no);};target.addEventListener(event,ok,{once:true});target.addEventListener('error',no,{once:true});});}
let brushLoading=null;
function fft(re,im,inverse=false){const n=re.length;for(let i=1,j=0;i<n;i++){let bit=n>>1;for(;j&bit;bit>>=1)j^=bit;j^=bit;if(i<j){[re[i],re[j]]=[re[j],re[i]];[im[i],im[j]]=[im[j],im[i]];}}for(let len=2;len<=n;len<<=1){const angle=(inverse?2:-2)*Math.PI/len,wr=Math.cos(angle),wi=Math.sin(angle);for(let i=0;i<n;i+=len){let ar=1,ai=0;for(let j=0;j<len/2;j++){const k=i+j,l=k+len/2,br=re[l]*ar-im[l]*ai,bi=re[l]*ai+im[l]*ar;re[l]=re[k]-br;im[l]=im[k]-bi;re[k]+=br;im[k]+=bi;[ar,ai]=[ar*wr-ai*wi,ar*wi+ai*wr];}}}if(inverse)for(let i=0;i<n;i++){re[i]/=n;im[i]/=n;}}
function isolateBrush(buffer,ctx){
 const rate=buffer.sampleRate,length=Math.round(1.2*rate),first=Math.round(478.8*rate),second=Math.round((482.2-2/30)*rate),a=new Float64Array(length),b=new Float64Array(length);
 for(let ch=0;ch<buffer.numberOfChannels;ch++){const input=buffer.getChannelData(ch);for(let i=0;i<length;i++){a[i]+=input[first+i]/buffer.numberOfChannels;b[i]+=input[second+i]/buffer.numberOfChannels;}}
 const N=1024,hop=256,window=Float64Array.from({length:N},(_,i)=>.5-.5*Math.cos(2*Math.PI*i/(N-1))),out=new Float64Array(length),norm=new Float64Array(length);
 for(let pos=-N+hop;pos<length;pos+=hop){const ar=new Float64Array(N),ai=new Float64Array(N),br=new Float64Array(N),bi=new Float64Array(N);for(let i=0;i<N;i++){const j=pos+i;if(j>=0&&j<length){ar[i]=a[j]*window[i];br[i]=b[j]*window[i];}}fft(ar,ai);fft(br,bi);const weights=new Float64Array(N);for(let k=0;k<N;k++){const aa=ar[k]*ar[k]+ai[k]*ai[k],bb=br[k]*br[k]+bi[k]*bi[k],cos=(ar[k]*br[k]+ai[k]*bi[k])/Math.max(1e-15,Math.sqrt(aa*bb)),ratio=Math.sqrt(Math.min(aa,bb)/Math.max(aa,bb,1e-15));weights[k]=Math.max(0,Math.min(1,(cos-.45)/.55))*Math.max(0,Math.min(1,(ratio-.35)/.65));}for(let k=0;k<N;k++){let weight=0;for(let d=-2;d<=2;d++)weight+=weights[(k+d+N)%N]/5;ar[k]=(ar[k]+br[k])*.5*weight;ai[k]=(ai[k]+bi[k])*.5*weight;}fft(ar,ai,true);for(let i=0;i<N;i++){const j=pos+i;if(j>=0&&j<length){out[j]+=ar[i]*window[i];norm[j]+=window[i]*window[i];}}}
 let peak=0;for(let i=0;i<length;i++){out[i]/=Math.max(.00001,norm[i]);out[i]*=Math.min(1,i/(rate*.012),(length-1-i)/(rate*.018));peak=Math.max(peak,Math.abs(out[i]));}const result=ctx.createBuffer(1,length,rate),samples=result.getChannelData(0);for(let i=0;i<length;i++)samples[i]=out[i]*.6/Math.max(peak,.0001);return result;
}
async function prepareBrush(bytes){if(brushLoading)return brushLoading;if(!engine)engine=new Sound();brushLoading=engine.ctx?engine.ctx.decodeAudioData(bytes.buffer.slice(0)).then(buffer=>{engine.buffers.brush_recorded=isolateBrush(buffer,engine.ctx);events.push({brushAudio:'original_recording_isolated'});refreshStart();}).catch(()=>{events.push({brushAudio:'unavailable'});refreshStart();}):Promise.resolve();return brushLoading;}
async function extractDog(){
 if(!DATA.gameplayVideo)return;
 const bytes=decode64(DATA.gameplayVideo.split(',')[1]),url=URL.createObjectURL(new Blob([bytes],{type:'video/mp4'})),reader=document.createElement('video');reader.muted=true;reader.src=url;prepareBrush(bytes);if(IM.dog){URL.revokeObjectURL(url);return;}const loaded=once(reader,'loadeddata');reader.load();await loaded;
 try{const info=DATA.motion.dogCapture,seeked=once(reader,'seeked');reader.currentTime=info.time;await seeked;const [x,y,w,h]=info.crop,scale=reader.videoWidth/320,dog=document.createElement('canvas');dog.width=w;dog.height=h;const c=dog.getContext('2d');c.drawImage(reader,x*scale,y*scale,w*scale,h*scale,0,0,w,h);const im=c.getImageData(0,0,w,h),p=im.data,valid=new Uint8Array(w*h);for(let i=0;i<w*h;i++){const r=p[i*4],g=p[i*4+1],b=p[i*4+2];valid[i]=b>r*.78&&g>r*.9?0:1;}
 let largest=[];const seen=new Uint8Array(w*h);for(let start=0;start<w*h;start++){if(!valid[start]||seen[start])continue;const group=[],stack=[start];seen[start]=1;while(stack.length){const i=stack.pop();group.push(i);const x=i%w,y=Math.floor(i/w);for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const xx=x+dx,yy=y+dy,j=yy*w+xx;if(xx<0||xx>=w||yy<0||yy>=h||seen[j]||!valid[j])continue;seen[j]=1;stack.push(j);}}if(group.length>largest.length)largest=group;}
 const mask=new Uint8Array(w*h);largest.forEach(i=>mask[i]=1);const outside=new Uint8Array(w*h),stack=[];for(let x=0;x<w;x++){stack.push(x,(h-1)*w+x);}for(let y=0;y<h;y++){stack.push(y*w,y*w+w-1);}while(stack.length){const i=stack.pop();if(outside[i]||mask[i])continue;outside[i]=1;const x=i%w,y=Math.floor(i/w);for(const [dx,dy]of[[1,0],[-1,0],[0,1],[0,-1]]){const xx=x+dx,yy=y+dy;if(xx>=0&&xx<w&&yy>=0&&yy<h&&!outside[yy*w+xx]&&!mask[yy*w+xx])stack.push(yy*w+xx);}}
 for(let i=0;i<w*h;i++)p[i*4+3]=mask[i]||!outside[i]?255:0;c.putImageData(im,0,0);IM.dog=dog;if(!animals.some(a=>a.id==='dog'))animals.push({id:'dog',key:'dog',x:136,y:140,anchor:info.anchor,radius:10,approach:[169,150]});events.push({dog:'original_gameplay_frame'});assetStatus();refreshStart();
 }finally{reader.pause();reader.removeAttribute('src');reader.load();URL.revokeObjectURL(url);}
}
async function installVideo(src,bytes,profile){
 video.pause();stopTitleMusic();titlePlayback=false;videoReady=false;videoFailure='';titleBytes=bytes;titleAudioLoading=null;titleProfile=profile||null;video.src=src;video.loop=!titleProfile;video.muted=titleProfile?true:muted;
 video.onloadeddata=()=>{videoReady=true;assetStatus();if(phase==='title'){video.currentTime=titleProfile?titleProfile.videoLoopStart:0;video.hidden=false;video.classList.add('visible');refreshStart();setHelp('Press Enter or Start title to play the original recording.');}};
 video.onerror=()=>{videoReady=false;videoFailure='The original title recording could not be played in this browser.';assetStatus();};video.load();
}
document.querySelector('#recording').onchange=async e=>{const file=e.target.files[0];if(!file)return;const bytes=await file.arrayBuffer();let profile=null;if(crypto.subtle&&DATA.titleRecording){const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).map(n=>n.toString(16).padStart(2,'0')).join('');if(digest===DATA.titleRecording.sha256)profile=DATA.titleRecording;}if(videoURL)URL.revokeObjectURL(videoURL);videoURL=URL.createObjectURL(file);installVideo(videoURL,bytes,profile);showTitle();};
start.onclick=()=>phase==='farm'?logJoy():playTitle();document.querySelector('#title').onclick=showTitle;
document.querySelector('#sound').onclick=()=>{sound();muted=!muted;engine.mute();if(!titleProfile||!titleMusic)video.muted=muted;document.querySelector('#sound').textContent=muted?'Sound off':'Sound on';document.querySelector('#sound').setAttribute('aria-pressed',String(muted));remember();};
document.querySelector('#full').onclick=()=>{if(document.fullscreenElement)document.exitFullscreen?.();else document.querySelector('main').requestFullscreen?.().catch(()=>{});};
canvas.onclick=e=>{sound();if(phase==='title'){if(!titlePlayback)playTitle();else enterFarm();return;}const b=canvas.getBoundingClientRect(),x=(e.clientX-b.left)*W/b.width,y=(e.clientY-b.top)*H/b.height;if(y>=237){input.focus();return;}input.blur();canvas.focus();care=null;const a=[...animals].reverse().find(a=>Math.abs(a.x-x)<a.radius+6&&y<a.y+7&&y>a.y-IM[a.key].height);if(a){visit(a);return;}pendingAnimal=null;route=pathTo(x,y);};
video.onclick=()=>titlePlayback?enterFarm():playTitle();input.oninput=()=>{joys[joyIndex]=input.value;remember();};input.onkeydown=e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();logJoy();}if(e.key==='Escape'){input.blur();canvas.focus();}};
document.addEventListener('keydown',e=>{if(e.target===input||e.target.closest('button,input')||e.isComposing)return;if(phase==='title'&&e.key==='Enter'){e.preventDefault();if(!titlePlayback)playTitle();else enterFarm();}else if(phase==='farm'&&e.key.startsWith('Arrow')){e.preventDefault();keys.add(e.key);input.blur();}else if(phase==='farm'&&e.key==='Enter'){e.preventDefault();input.focus();}});
document.addEventListener('keyup',e=>keys.delete(e.key));addEventListener('blur',()=>{keys.clear();route=[];});document.addEventListener('visibilitychange',()=>{last=0;keys.clear();});addEventListener('resize',fit);document.addEventListener('fullscreenchange',fit);
Promise.all(Object.entries(DATA.images).map(([key,src])=>new Promise((ok,no)=>{const im=new Image();im.onload=()=>{IM[key]=im;ok();};im.onerror=no;im.src=src;}))).then(()=>{FONT=font();ready=true;document.querySelector('#sound').textContent=muted?'Sound off':'Sound on';document.querySelector('#sound').setAttribute('aria-pressed',String(muted));titleAt=performance.now();phaseTo(new URLSearchParams(location.search).has('farm')?'farm':'title');if(DATA.titleVideo){const bytes=decode64(DATA.titleVideo.split(',')[1]).buffer;videoURL=URL.createObjectURL(new Blob([bytes],{type:'video/mp4'}));installVideo(videoURL,bytes,DATA.titleProfile);}if(DATA.gameplayVideo)extractDog().catch(()=>{events.push({dog:'unavailable'});setHelp('The dog recording could not be decoded.');refreshStart();});assetStatus();refreshStart();}).catch(()=>setHelp('A required local image could not load. Rebuild the mockup from its code kit.'));
fit();requestAnimationFrame(render);
window.OutdoorMockup={status:()=>({phase,ready,farmer:{...farmer},route:[...route],joyIndex,joys:[...joys],care:care?{animal:care.animal.id,frame:care.frame}:null,muted,titleVideoReady:videoReady,titleVideoPaused:video.paused,titlePlayback,titleAudioSource:titleMusic?'original_uploaded_recording':null,titleProfile:!!titleProfile,nativeWalkingReady:ready,walkOnly:true,recordedBrushReady:!!engine?.buffers.brush_recorded,titleTime:video.currentTime,hasDog:!!IM.dog,hasHorse:!!IM.horse,events:[...events],audioEvents:engine?.events||[]}),enterFarm,showTitle,pathTo,allowed,visitAnimal:id=>visit(animals.find(a=>a.id===id)),record:()=>({canvas,audio:engine?.record}),storageKey:STORE};

/* Ground coordinates are separate from the background artwork and sprite poses. */
(()=>{
 'use strict';
 const yard=[[62,138],[117,113],[166,104],[182,91],[189,50],[211,47],[212,83],[269,112],[290,117],[335,117],[335,142],[322,153],[328,179],[260,219],[134,219],[88,196],[61,178]];
 const structures={
  house:[[25,58],[106,0],[173,47],[172,94],[96,127],[41,111]],
  barn:[[213,0],[340,0],[340,77],[333,95],[287,109],[214,79]],
  crates:[[301,94],[329,78],[343,86],[343,99],[316,114],[301,104]],
  mailbox:[[160,80],[178,82],[178,101],[160,101]],
  trough:[[243,150],[261,140],[280,147],[280,160],[257,172],[243,163]],
  coop:[[268,148],[310,126],[332,153],[331,180],[287,197],[268,180]],
  tomatoes:[[49,167],[84,139],[119,160],[84,185]],
  corn:[[88,194],[137,158],[178,180],[126,208]]
 };
 function inside(x,y,points){let yes=false;for(let i=0,j=points.length-1;i<points.length;j=i++){const a=points[i],b=points[j];if((a[1]>y)!==(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])yes=!yes;}return yes;}
 function edgeDistance(x,y,a,b,rx,ry){const ax=(a[0]-x)/rx,ay=(a[1]-y)/ry,bx=(b[0]-x)/rx,by=(b[1]-y)/ry,dx=bx-ax,dy=by-ay,t=Math.max(0,Math.min(1,-(ax*dx+ay*dy)/(dx*dx+dy*dy)));return Math.hypot(ax+t*dx,ay+t*dy);}
 function clear(x,y,rx=7,ry=3){
  if(!inside(x,y,yard))return false;
  for(let i=0;i<yard.length;i++)if(edgeDistance(x,y,yard[i],yard[(i+1)%yard.length],rx,ry)<1)return false;
  for(const polygon of Object.values(structures)){
   if(inside(x,y,polygon))return false;
   for(let i=0;i<polygon.length;i++)if(edgeDistance(x,y,polygon[i],polygon[(i+1)%polygon.length],rx,ry)<1)return false;
  }
  return true;
 }
 function segment(x1,y1,x2,y2,rx=7,ry=3,extra=()=>true){const distance=Math.hypot(x2-x1,y2-y1),steps=Math.max(1,Math.ceil(distance));for(let i=0;i<=steps;i++){const t=i/steps,x=x1+(x2-x1)*t,y=y1+(y2-y1)*t;if(!clear(x,y,rx,ry)||!extra(x,y))return false;}return true;}
 function path(from,to,rx,ry){
  if(segment(from.x,from.y,to.x,to.y,rx,ry))return [{...to}];
  const nodes=[{x:from.x,y:from.y,cost:0,score:0,u:0,v:0}],seen=new Map(),parents=new Map(),key=(u,v)=>u+','+v;let goal=null;
  for(let count=0;nodes.length&&count<6000;count++){
   nodes.sort((a,b)=>a.score-b.score);const p=nodes.shift(),pk=key(p.u,p.v);
   if(Math.hypot(p.x-to.x,p.y-to.y)<8&&segment(p.x,p.y,to.x,to.y,rx,ry)){goal=p;break;}
   for(const [du,dv]of [[1,0],[-1,0],[0,1],[0,-1]]){const u=p.u+du,v=p.v+dv,x=from.x+3*(u-v),y=from.y+1.5*(u+v),k=key(u,v),cost=p.cost+3.36;if(cost>=(seen.get(k)??Infinity)||!segment(p.x,p.y,x,y,rx,ry))continue;seen.set(k,cost);parents.set(k,p);nodes.push({x,y,u,v,cost,score:cost+Math.hypot(x-to.x,y-to.y)});}
  }
  if(!goal)return [];const out=[{...to}];for(let p=goal;p&&(p.u||p.v);p=parents.get(key(p.u,p.v)))out.push({x:p.x,y:p.y});return out.reverse();
 }
 window.FarmGround={yard,structures,clear,segment,path,footprint:{cow:[22,8],sheep:[15,6],chicken:[11,4],dog:[11,4]}};
})();

/* Isolated visual layer. The approved walking renderer and movement stay intact. */
(()=>{
 'use strict';
 const cfg=DATA.animalMotion,approvedDrawFarm=drawFarm,approvedDrawFarmer=drawFarmer,basePhase=phaseTo,baseVisit=visit,baseIdleDown=DATA.idleDown,baseIdleUp=DATA.idleUp;
 const layer=document.createElement('canvas');layer.width=W;layer.height=H;const ground=layer.getContext('2d');ground.imageSmoothingEnabled=false;
 const originalBackground=()=>IM.farm,states=[],log=[];let installed=false,paused=false,clock=0,previous=0,lastPeteMove=0,selectedPetePose=null,seed=37191;
 const hooks={petePose:null,onFrame:null,busy:false},trail=[];let trailPete=null,dogActive=false;
 const random=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return(seed>>>0)/4294967296;};

 function installCalmPoses(){cfg.species=DATA.calmAnimals.species;cfg.poses={...cfg.poses,...Object.fromEntries(Object.entries(DATA.calmAnimals.frames).map(([key,f])=>[key,{size:f.size,anchor:f.anchor}]))};}
 function resizePoses(){for(const [key,p]of Object.entries(cfg.poses)){const source=IM[key],c=document.createElement('canvas');c.width=p.size[0];c.height=p.size[1];const ctx=c.getContext('2d');ctx.imageSmoothingEnabled=true;ctx.drawImage(source,0,0,c.width,c.height);IM[key]=c;}}
 function excerpt(source,start,duration,normalize=false){
  const rate=source.sampleRate,length=Math.round(duration*rate),offset=Math.round(start*rate),buffer=engine.ctx.createBuffer(source.numberOfChannels,length,rate);let peak=0;
  for(let ch=0;ch<source.numberOfChannels;ch++){const from=source.getChannelData(ch),to=buffer.getChannelData(ch);for(let i=0;i<length;i++){to[i]=from[offset+i]*Math.min(1,i/(rate*.008),(length-1-i)/(rate*.012));peak=Math.max(peak,Math.abs(to[i]));}}
  if(normalize&&peak>0)for(let ch=0;ch<buffer.numberOfChannels;ch++){const a=buffer.getChannelData(ch);for(let i=0;i<a.length;i++)a[i]*=.5/peak;}return buffer;
 }
 prepareBrush=async function(bytes){if(brushLoading)return brushLoading;if(!engine)engine=new Sound();brushLoading=engine.ctx?engine.ctx.decodeAudioData(bytes.buffer.slice(0)).then(source=>{engine.buffers.brush_recorded=isolateBrush(source,engine.ctx);log.push('brush_ready_supplied_watering_retained');}):Promise.resolve();return brushLoading;};
 function inPolygon(x,y,points){let yes=false;for(let i=0,j=points.length-1;i<points.length;j=i++){const a=points[i],b=points[j];if((a[1]>y)!==(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])yes=!yes;}return yes;}
 function actionMask(surface,info,index,reference){
  const c=surface.getContext('2d'),im=c.getImageData(0,0,surface.width,surface.height),p=im.data,w=surface.width,h=surface.height;
  const person=[[13,19],[17,13],[23,10],[33,10],[38,13],[40,18],[44,19],[44,23],[39,26],[39,34],[40,39],[38,48],[33,55],[26,56],[19,54],[16,48],[12,43],[12,37],[16,34],[18,27],[14,24]];
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   const i=(y*w+x)*4,r=p[i],green=p[i+1],b=p[i+2],soil=r>b*1.55&&green>b*1.5&&r>70&&r<green*1.6,red=r>green*1.6;
   let region,protectedCore,waterSpray=false;
   if(info.kind==='water_reference'){
    const grass=green>r*1.18&&green>b*1.4,body=inPolygon(x,y,info.bodyPolygon)&&!grass;
    const can=x>=28&&x<=54&&y>=12&&y<=49&&b>r*1.12&&b>green*.9&&b>50;
    // Compare the same dry tile after the pour to retain faint landing
    // droplets without importing the soil texture around them.
    waterSpray=info.pourFrames.includes(index)&&x>=(index>=12?26:34)&&x<=60&&y>=20&&b>r*.6&&green>r*.8&&b>green*.6&&Math.max(r,green,b)>100&&b>reference[i+2]+12;
    p[i+3]=body||can||waterSpray?255:0;continue;
   }else{
    region=inPolygon(x,y,person)||(info.kind==='pickup'&&x>=10&&x<=31&&y>=17&&y<=54);
    protectedCore=x>=20&&x<=38&&y>=24&&y<=43;
    if(info.kind==='feed')protectedCore=protectedCore||(x>=16&&x<=35&&y>=16&&y<=38);
   }
   p[i+3]=region&&(!soil||protectedCore||red||waterSpray)?255:0;
  }
  c.putImageData(im,0,0);if(!info.flip)return surface;
  const flipped=document.createElement('canvas');flipped.width=w;flipped.height=h;const f=flipped.getContext('2d');f.translate(w,0);f.scale(-1,1);f.drawImage(surface,0,0);return flipped;
 }
 async function captureActions(reader,info,prefix){
  const frames=[],surfaces=[];
  for(let i=0;i<info.times.length;i++){
   const seeked=once(reader,'seeked');reader.currentTime=info.times[i];await seeked;const [x,y,w,h]=info.crop,[nw,nh]=info.nativeSize,[vx,vy,vw,vh]=info.sourceViewport||[0,0,reader.videoWidth,reader.videoHeight],surface=document.createElement('canvas');surface.width=w;surface.height=h;surface.getContext('2d').drawImage(reader,vx+x*vw/nw,vy+y*vh/nh,w*vw/nw,h*vh/nh,0,0,w,h);
   const key=prefix+i;surfaces.push(surface);frames.push({key,anchor_feet:[info.flip?w-1-info.anchor[0]:info.anchor[0],info.anchor[1]],draw_size:[w,h]});
  }
  const last=surfaces.at(-1),reference=info.kind==='water_reference'?last.getContext('2d').getImageData(0,0,last.width,last.height).data:null;
  surfaces.forEach((surface,i)=>{IM[frames[i].key]=actionMask(surface,info,i,reference);});
  return frames;
 }
 // The set-down cue comes from the supplied pickup/drop demonstration at
 // 8.915 s. A time-median spectrum removes sustained background music.
 function isolateSetDown(source){
  const rate=source.sampleRate,N=1024,hop=128,begin=8.915,duration=.245,length=Math.round(duration*rate),start=Math.round(begin*rate),frames=[],win=Float64Array.from({length:N},(_,i)=>.5-.5*Math.cos(2*Math.PI*i/(N-1))),floor=new Float64Array(N);
  for(let t=8.74;t<9.36;t+=hop/rate){const re=new Float64Array(N),im=new Float64Array(N),off=Math.round(t*rate);for(let i=0;i<N;i++)for(let ch=0;ch<source.numberOfChannels;ch++)re[i]+=source.getChannelData(ch)[off+i]*win[i]/source.numberOfChannels;fft(re,im);frames.push(Float64Array.from(re,(v,k)=>Math.hypot(v,im[k])));}
  for(let k=0;k<N;k++){const bins=frames.map(f=>f[k]).sort((a,b)=>a-b);floor[k]=bins[Math.floor(bins.length*.5)];}
  const out=new Float64Array(length),weight=new Float64Array(length);
  for(let pos=-N+hop;pos<length;pos+=hop){const re=new Float64Array(N),im=new Float64Array(N);for(let i=0;i<N;i++){const j=pos+i;if(j>=0&&j<length)for(let ch=0;ch<source.numberOfChannels;ch++)re[i]+=source.getChannelData(ch)[start+j]*win[i]/source.numberOfChannels;}fft(re,im);
   for(let k=0;k<N;k++){const f=Math.min(k,N-k)*rate/N,m=Math.hypot(re[k],im[k]),gain=f<170||f>3500?0:Math.max(0,1-floor[k]*2.8/Math.max(m,1e-12));re[k]*=gain;im[k]*=gain;}fft(re,im,true);for(let i=0;i<N;i++){const j=pos+i;if(j>=0&&j<length){out[j]+=re[i]*win[i];weight[j]+=win[i]*win[i];}}}
  let peak=0;for(let i=0;i<length;i++){out[i]=out[i]/Math.max(.001,weight[i])*Math.min(1,i/(rate*.008),(length-1-i)/(rate*.02));peak=Math.max(peak,Math.abs(out[i]));}const b=engine.ctx.createBuffer(1,length,rate),samples=b.getChannelData(0);for(let i=0;i<length;i++)samples[i]=out[i]*.45/Math.max(peak,.0001);return b;
 }
 async function preparePickup(){
  if(!engine)engine=new Sound();await engine.loading;if(!engine.ctx)return;
  // The user-supplied single footfall is already decoded by Sound. Keep its
  // original pitch and timing; walking triggers it on the existing footfalls.
  if(!engine.buffers.step)throw Error('The supplied footstep could not load.');
  engine.buffers.chicken_pickup=excerpt(engine.buffers.pickup_native,.16,.78);
  const clip=await engine.ctx.decodeAudioData(decode64(cfg.pickupVideo.split(',')[1]).buffer);
  engine.buffers.set_down=isolateSetDown(clip);log.push('reference_chicken_set_down_ready','user_supplied_footstep_ready');
 }
 let dogLoading;
 extractDog=async()=>{
  if(dogLoading)return dogLoading;
  dogLoading=(async()=>{
   installCalmPoses();
   const bytes=decode64(DATA.gameplayVideo.split(',')[1]);await prepareBrush(bytes);
   const waterBytes=decode64(DATA.wateringVideo.split(',')[1]),url=URL.createObjectURL(new Blob([waterBytes],{type:'video/mp4'})),reader=document.createElement('video');reader.muted=true;reader.src=url;
   try{const loaded=once(reader,'loadeddata');reader.load();await loaded;cfg.waterFrames=await captureActions(reader,cfg.watering,'day_water_');log.push('owner_reference_watering_frames_ready');}
   finally{reader.pause();reader.removeAttribute('src');reader.load();URL.revokeObjectURL(url);}
   const pickupBytes=decode64(cfg.pickupVideo.split(',')[1]),pickupURL=URL.createObjectURL(new Blob([pickupBytes],{type:'video/mp4'})),pickReader=document.createElement('video');pickReader.muted=true;pickReader.src=pickupURL;
   try{const loaded=once(pickReader,'loadeddata');pickReader.load();await loaded;cfg.pickupFrames=await captureActions(pickReader,cfg.pickup,'day_pickup_');await preparePickup();}
   finally{pickReader.pause();pickReader.removeAttribute('src');pickReader.load();URL.revokeObjectURL(pickupURL);}
   const key=cfg.species.dog.front.stand;IM.dog=IM[key];
   if(!animals.some(a=>a.id==='dog'))animals.push({id:'dog',key,x:146,y:148,anchor:cfg.poses[key].anchor,radius:10,approach:[177,134]});
   log.push('reviewed_calm_animal_frames_ready');return cfg.species.dog.front.walk;
  })();return dogLoading;
 };
 function shadow(ctx,x,y,rx,ry){
  ctx.fillStyle='rgba(40,43,20,.10)';ctx.beginPath();ctx.ellipse(Math.round(x)+1,Math.round(y)+1,rx+3,ry+1.5,0,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='rgba(36,39,17,.16)';ctx.beginPath();ctx.ellipse(Math.round(x),Math.round(y),rx,ry,0,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='rgba(28,31,14,.23)';ctx.beginPath();ctx.ellipse(Math.round(x),Math.round(y),rx*.6,Math.max(1,ry*.5),0,0,Math.PI*2);ctx.fill();
 }
 function addState(a,index){
  const type=a.id.startsWith('hen')?'chicken':a.id;
  if(type==='dog'){a.x=146;a.y=148;}
  const offsets={cow:4.3,sheep:3.2,hen:1.1,dog:Infinity};
  const s={animal:a,type,home:[a.x,a.y],view:'front',flip:false,travel:null,distance:0,nextMove:offsets[a.id],idleOffset:index*.83,pose:null,changes:0,moved:0};
  if(type==='chicken')s.view='front';states.push(s);pose(s,cfg.species[type][s.view].stand);approach(s);
 }
 function pose(s,key){if(s.pose!==key){s.changes++;s.pose=key;}const a=s.animal;a.key=key;a.anchor=cfg.poses[key].anchor;a.flip=s.flip;}
 function npcAllowed(s,x,y){
  if(!FarmGround.clear(x,y,...FarmGround.footprint[s.type]))return false;
  const a=s.animal;
  const separation=Math.hypot((x-farmer.x)/(a.radius+11),(y-farmer.y)/(a.radius*.5+8)),previousSeparation=Math.hypot((a.x-farmer.x)/(a.radius+11),(a.y-farmer.y)/(a.radius*.5+8));
  if(separation<1&&separation<=previousSeparation)return false;
  let from=farmer;
  for(const to of route){const dx=to.x-from.x,dy=to.y-from.y,den=dx*dx+dy*dy,t=den?Math.max(0,Math.min(1,((x-from.x)*dx+(y-from.y)*dy)/den)):0;
   if(Math.hypot(x-from.x-t*dx,y-from.y-t*dy)<a.radius+7)return false;from=to;}
  return !animals.some(b=>b!==a&&Math.hypot((x-b.x)/(a.radius+b.radius+2),(y-b.y)/((a.radius+b.radius)*.5+3))<1);
 }
 function beginStep(s){
  const a=s.animal;
  for(let attempt=0;attempt<12;attempt++){
   let [dx,dy]=[[2,1],[-2,-1],[-2,1],[2,-1]][Math.floor(random()*4)];
   const amount=16+random()*22,length=Math.hypot(dx,dy),x=a.x+dx/length*amount,y=a.y+dy/length*amount;
   if(!FarmGround.segment(a.x,a.y,x,y,...FarmGround.footprint[s.type],(u,v)=>npcAllowed(s,u,v)))continue;
   s.travel={x,y};s.view=dy<0?'back':'front';s.flip=dx>0;s.distance=0;s.nextMove=clock+2+random()*3;return;
  }
  s.nextMove=clock+1.5;
 }
 function approach(s){
  const a=s.animal;
  if(s.type==='cow'||s.type==='sheep'){
   // The muzzle is on the opposite side of the sprite from this flank.
   // Leave room for Pete's feet and aim his raised brush at the body.
   const side=s.flip?-1:1,candidates=[[side*(a.radius+3),8],[side*(a.radius+7),11],[-side*8,a.radius*.5+4.5],[-side*10,a.radius*.5+6.5]];
   for(const [dx,dy]of candidates){const x=a.x+dx,y=a.y+dy;if(allowed(x,y)){a.approach=[x,y];a.brushingSide=side>0?'right_flank':'left_flank';return true;}}
   a.approach=null;return false;
  }
  for(const padding of [5,11,18])for(const [dx,dy]of [[-1,1],[1,1],[-1,-1],[1,-1]]){
   const x=a.x+dx*(a.radius+padding),y=a.y+dy*5;if(allowed(x,y)){a.approach=[x,y];return true;}
  }
  return false;
 }
 visit=function(a){const s=states.find(s=>s.animal===a);if(s?.type==='dog'&&!approach(s))return;if(s&&(s.type==='cow'||s.type==='sheep')&&!approach(s)){setHelp('There is no clear space beside the animal yet. Try the visit again in a moment.');return;}baseVisit(a);};
 // The dog retraces Pete's footsteps instead of taking a straight line through the yard.
 allowed=(x,y)=>FarmGround.clear(x,y)&&!animals.some(a=>a.id!=='dog'&&Math.pow((x-a.x)/(a.radius+3),2)+Math.pow((y-a.y)/(a.radius*.55+3),2)<1);
 function restFrame(cycle,t){let left=t%cycle.reduce((sum,f)=>sum+f.hold,0);for(const f of cycle){if(left<f.hold)return f;left-=f.hold;}return cycle[0];}
 function resetTrail(){const dog=states.find(s=>s.type==='dog');if(dog)dog.restSince=clock;trail.length=0;trailPete={x:farmer.x,y:farmer.y};if(dog)trail.push({x:dog.animal.x,y:dog.animal.y},{...trailPete});dogActive=false;}
 function followDog(dt){
  const s=states.find(s=>s.type==='dog');if(!s)return;
  if(!trailPete||Math.hypot(farmer.x-trailPete.x,farmer.y-trailPete.y)>=1){trailPete={x:farmer.x,y:farmer.y};trail.push({...trailPete});}
  const a=s.animal;if(a.carried){dogActive=false;pose(s,'day_empty');return;}if(a===pendingAnimal||a===care?.animal){dogActive=false;s.restSince=clock;pose(s,cfg.species.dog.front.stand);return;}
  const remaining=()=>{let p=a,total=0;for(const q of trail){total+=Math.hypot(q.x-p.x,q.y-p.y);p=q;}return total;};
  const motion=DATA.calmAnimals.motion.dog;dogActive=!paused&&(remaining()>29||(dogActive&&remaining()>28.05));let budget=dogActive?Math.min(Math.max(0,remaining()-28),dt*motion.pixelsPerPose*motion.posesPerSecond):0,walked=0;
  while(budget>0&&trail.length){const q=trail[0],dx=q.x-a.x,dy=q.y-a.y,distance=Math.hypot(dx,dy);if(distance<.01){trail.shift();continue;}const amount=Math.min(distance,budget),x=a.x+dx/distance*amount,y=a.y+dy/distance*amount;if(!FarmGround.segment(a.x,a.y,x,y,...FarmGround.footprint.dog)){
    const i=trail.findIndex(p=>FarmGround.clear(p.x,p.y,...FarmGround.footprint.dog));const detour=i<0?[]:FarmGround.path(a,trail[i],...FarmGround.footprint.dog);if(detour.length){trail.splice(0,i+1,...detour);}dogActive=false;break;
   }a.x=x;a.y=y;s.flip=dx>0;s.view=dy<0?'back':'front';walked+=amount;budget-=amount;if(amount>=distance-.001)trail.shift();}
  s.distance+=walked;s.moved+=walked;const family=cfg.species.dog[s.view];
  if(walked>.001){s.restSince=clock;pose(s,family.walk[Math.floor(s.distance/DATA.calmAnimals.motion.dog.pixelsPerPose)%family.walk.length]);}
  else{const rest=clock-(s.restSince??clock);if(rest<.7)pose(s,family.stand);else if(rest<.86&&s.view==='back')pose(s,'calm_dog_2');else{s.view='front';pose(s,restFrame(DATA.fieldIdle.dogCycle,Math.max(0,rest-.86)).key);}}
 }
 function update(now){
  const dt=previous?Math.min(.05,(now-previous)/1000):0;previous=now;if(!paused)clock+=dt;
  if(farmer.moving||care)lastPeteMove=clock;
  if(hooks.onFrame)hooks.onFrame(now,dt);
  followDog(dt);
  const occupied=hooks.busy;
  for(const s of states){
   const a=s.animal;
   if(s.type==='dog')continue;
   if(a.carried){pose(s,'day_empty');continue;}
   const reserved=a===pendingAnimal||a===care?.animal;
   if(!paused&&!occupied&&!reserved&&clock>=s.nextMove&&!s.travel)beginStep(s);
   let walking=false;
   if(s.travel&&!paused&&!occupied&&!reserved){
    const motion=DATA.calmAnimals.motion[s.type],dx=s.travel.x-a.x,dy=s.travel.y-a.y,distance=Math.hypot(dx,dy),amount=Math.min(distance,dt*motion.pixelsPerPose*motion.posesPerSecond);
    if(distance<.05){s.travel=null;s.nextMove=clock+2+random()*3;}
    else{const x=a.x+dx/distance*amount,y=a.y+dy/distance*amount;if(npcAllowed(s,x,y)){a.x=x;a.y=y;s.distance+=amount;s.moved+=amount;walking=true;}else{s.travel=null;s.nextMove=clock+2;}}
   }
   const family=cfg.species[s.type][s.view];
   if(walking)pose(s,family.walk[Math.floor(s.distance/DATA.calmAnimals.motion[s.type].pixelsPerPose)%family.walk.length]);
   else{
    const t=(clock+s.idleOffset)%4.8,active=t<1.3&&!care;
    if(s.type==='cow'&&!s.travel&&!reserved&&Math.floor(clock/7)%2===0)s.view='front';
    const resting=cfg.species[s.type][s.view];
    if(s.type==='chicken'){const peck=t>=.15&&t<=.95&&!care;pose(s,peck?resting.idle[Math.min(resting.idle.length-1,Math.floor((t-.15)/.8*resting.idle.length))]:resting.stand);}
    else pose(s,active?resting.idle[Math.min(resting.idle.length-1,Math.floor(t/1.3*resting.idle.length))]:resting.stand);
   }
   approach(s);
  }
  selectedPetePose=null;
  if(hooks.waiting&&!farmer.moving&&!care&&clock-lastPeteMove>.7&&['NW','NE'].includes(farmer.facing)){farmer.facing='SW';farmer.flip=false;}
  if(!farmer.moving&&!care&&!['NW','NE'].includes(farmer.facing))selectedPetePose=DATA.fieldIdle.peteFrames[restFrame(DATA.fieldIdle.peteCycle,clock-lastPeteMove).frame];
 }
 drawFarmer=function(){
  if(hooks.petePose&&!farmer.moving){const f=hooks.petePose;g.save();g.translate(Math.round(farmer.x),Math.round(farmer.y));if(f.flip??farmer.flip)g.scale(-1,1);g.drawImage(IM[f.key],-f.anchor_feet[0],-f.anchor_feet[1]);g.restore();return;}
  if(!installed||farmer.moving||care){approvedDrawFarmer();return;}
  if(selectedPetePose){const f=selectedPetePose;g.save();g.translate(Math.round(farmer.x),Math.round(farmer.y));if(farmer.flip)g.scale(-1,1);g.drawImage(IM[f.key],-f.anchor_feet[0],-f.anchor_feet[1]);g.restore();return;}
  approvedDrawFarmer();
 };
 drawFarm=function(now){
  if(!installed){approvedDrawFarm(now);return;}
  update(now);const background=originalBackground();ground.drawImage(background,0,0,W,H);
  for(const s of states){if(s.animal.carried)continue;const radius={cow:[14,4],sheep:[10,3],chicken:[6,2],dog:[9,3]}[s.type];shadow(ground,s.animal.x,s.animal.y,...radius);}
  const standing=hooks.petePose||selectedPetePose||(['NW','NE'].includes(farmer.facing)?baseIdleUp:baseIdleDown);let feet=farmer.y-1;
  if(!farmer.moving&&!care&&!hooks.petePose){const im=IM[standing.key],size=standing.draw_size||[im.width,im.height];feet=farmer.y+size[1]-1-standing.anchor_feet[1];}
  shadow(ground,farmer.x,feet,9,3);IM.farm=layer;
  try{approvedDrawFarm(now);}finally{IM.farm=background;}
 };
 // Original actor renderer needs the chosen NPC's horizontal facing too.
 const baseActor=actor;
 actor=function(key,anchor,x,y,flip=false){const s=states.find(s=>s.pose===key&&s.animal.x===x&&s.animal.y===y);baseActor(key,anchor,x,y,s?s.flip:flip);};
 function reset(){clock=0;lastPeteMove=0;previous=0;keys.clear();route=[];care=null;pendingAnimal=null;reaction=null;farmer.x=187;farmer.y=164;farmer.distance=0;farmer.moving=false;for(const s of states){[s.animal.x,s.animal.y]=s.home;s.travel=null;s.nextMove=s.type==='dog'?Infinity:1+random()*5;approach(s);}resetTrail();}
 window.FarmActors={hooks,status:()=>({ready:installed,clock,dogActive,petePose:(hooks.petePose||selectedPetePose)?.key||null,animals:states.map(s=>({id:s.animal.id,x:s.animal.x,y:s.animal.y,pose:s.pose,view:s.view,flip:s.flip,moved:s.moved,changes:s.changes,approach:s.animal.approach?[...s.animal.approach]:null,brushingSide:s.animal.brushingSide||null})),events:[...log]}),reset,place(id,x,y){const s=states.find(s=>s.animal.id===id);if(s){s.animal.x=x;s.animal.y=y;s.home=[x,y];s.travel=null;approach(s);}},placeDog(x,y){const s=states.find(s=>s.type==='dog');if(!s)return;s.animal.x=x;s.animal.y=y;resetTrail();},resetTrail};
 async function boot(){
  while(!ready)await new Promise(resolve=>requestAnimationFrame(resolve));resizePoses();
  await extractDog();for(let i=animals.length-1;i>=0;i--)if(animals[i].id==='hen2')animals.splice(i,1);animals.forEach(addState);installed=true;resetTrail();log.push('native_animals_ready');window.dispatchEvent(new Event('farm-actors-ready'));refreshStart();
 }
 boot().catch(e=>{log.push('error:'+e.message);setHelp('The original action frames could not load. '+e.message);});
})();

/* Recreated night spring. Original character pixels; no recorded scene playback. */
(()=>{
 'use strict';
 const cfg=DATA.springScene,clamp=x=>Math.max(0,Math.min(1,x)),mix=(a,b,t)=>a+(b-a)*t,lerp=(a,b,t)=>[mix(a[0],b[0],t),mix(a[1],b[1],t)];
 const length=(a,b)=>Math.hypot(b[0]-a[0],b[1]-a[1]),approach=length(cfg.route[0],cfg.route[1]),inside=length(cfg.route[1],cfg.route[2]),pace=DATA.motion.speed;
 const times={walk:.35,opening:.35+approach/pace+cfg.doorPause};times.enter=times.opening+cfg.doorDuration;times.close=times.enter+inside/pace;times.change=times.close+cfg.doorDuration;times.transition=times.change+cfg.changeDuration;times.jump=times.transition+cfg.jump.prepare;times.land=times.jump+cfg.jump.duration;times.bath=times.land+cfg.jump.landing;
 const cueTimes=[times.opening,times.close,times.jump,times.land],cueKeys=['door_open','door_close','jump','water_splash'];
 let time=0,started=false,cues=0,lastStep=-1,previousDistance=0,background=null,arrivalFrame=null,poseKey=null,dogTravel=0,dogMoving=false,dogRestTime=0,dogPoseKey=null,dogMode='standing';
 const dogPath=cfg.dogRoute,dogLength=dogPath.slice(1).reduce((sum,p,i)=>sum+length(dogPath[i],p),0);
 function phase(){if(time<times.walk)return'arrival';if(time<times.opening-cfg.doorPause)return'approach';if(time<times.opening)return'waiting_at_door';if(time<times.enter)return'opening_doors';if(time<times.close)return'entering_hut';if(time<times.change)return'closing_doors';if(time<times.transition)return'changing';if(time<times.jump)return'preparing_jump';if(time<times.land)return'jumping_into_water';if(time<times.bath)return'settling_in_water';return'bathing';}
 function distance(){if(time<times.walk)return 0;if(time<times.opening-cfg.doorPause)return Math.min(approach,(time-times.walk)*pace);if(time<times.enter)return approach;return approach+Math.min(inside,Math.max(0,time-times.enter)*pace);}
 function along(points,d){for(let i=1;i<points.length;i++){const a=points[i-1],b=points[i],l=length(a,b);if(d<=l||i===points.length-1){const t=clamp(d/l);return{x:mix(a[0],b[0],t),y:mix(a[1],b[1],t),dx:b[0]-a[0],dy:b[1]-a[1]};}d-=l;}}
 function doorAmount(){if(time<times.opening)return 0;if(time<times.enter)return clamp((time-times.opening)/cfg.doorDuration);if(time<times.close)return 1;if(time<times.change)return 1-clamp((time-times.close)/cfg.doorDuration);return 0;}
 function begin(settled=false){started=true;time=settled?times.bath+10:0;cues=settled?cueTimes.length:0;lastStep=-1;previousDistance=settled?approach+inside:0;poseKey=null;dogTravel=settled?dogLength:0;dogMoving=false;dogRestTime=0;dogPoseKey=null;dogMode='standing';if(settled)arrivalFrame=null;}
 function captureArrival(){if(!arrivalFrame){arrivalFrame=document.createElement('canvas');arrivalFrame.width=W;arrivalFrame.height=H;}arrivalFrame.getContext('2d').drawImage(canvas,0,0);}
 function drawArrival(){if(!arrivalFrame||time>=times.walk)return;g.save();g.globalAlpha=1-clamp(time/times.walk);g.drawImage(arrivalFrame,0,0);g.restore();}
 function advance(dt){if(!started)return;time+=dt;const d=distance(),moving=d>previousDistance+.001;if(moving){const step=Math.floor(d/(DATA.motion.pixelsPerPose*4));if(step!==lastStep){engine?.play('step',.16);lastStep=step;}}previousDistance=d;const motion=DATA.calmAnimals.motion.dog,target=dogLength*clamp(d/approach),travel=Math.min(Math.max(0,target-dogTravel),dt*motion.pixelsPerPose*motion.posesPerSecond);dogMoving=travel>.001;dogTravel+=travel;
  if(time>=times.bath&&dogTravel>=dogLength-.01&&!dogMoving)dogRestTime+=dt;
  while(cues<cueTimes.length&&time>=cueTimes[cues]){engine?.play(cueKeys[cues],cues>=2?.4:.45);cues++;}
 }
 function polygon(points){g.beginPath();points.forEach((p,i)=>i?g.lineTo(...p):g.moveTo(...p));g.closePath();}
 function prepareBackground(){if(background)return;background=document.createElement('canvas');background.width=W;background.height=H;const q=background.getContext('2d');q.imageSmoothingEnabled=false;q.drawImage(IM.spring_night,0,0,W,H);}
 function paintDoorPanel(source,target,shade){
  // Each wooden leaf is one affine surface. Splitting it into two clipped
  // triangles left a diagonal seam and made the texture appear to buckle.
  const [a,b,,c]=source,[p,q,,r]=target,ux=b[0]-a[0],uy=b[1]-a[1],vx=c[0]-a[0],vy=c[1]-a[1],det=ux*vy-vx*uy;if(Math.abs(det)<.00001)return;
  const dx=q[0]-p[0],dy=q[1]-p[1],ex=r[0]-p[0],ey=r[1]-p[1],A=(dx*vy-ex*uy)/det,C=(ex*ux-dx*vx)/det,B=(dy*vy-ey*uy)/det,D=(ey*ux-dy*vx)/det;
  g.save();polygon(target);g.clip();g.transform(A,B,C,D,p[0]-A*a[0]-C*a[1],p[1]-B*a[0]-D*a[1]);g.drawImage(background,0,0);g.restore();
  g.save();polygon(target);g.fillStyle='rgba(0,0,0,'+shade+')';g.fill();g.restore();
 }
 function doorPanels(amount){
  const [a,b,c,d]=cfg.doorQuad,m=lerp(a,b,cfg.doorSplit),n=lerp(d,c,cfg.doorSplit),t=clamp(amount),angle=t*t*(3-2*t)*Math.PI/2;
  const swing=(free,hinge)=>[hinge[0]+(free[0]-hinge[0])*Math.cos(angle)+cfg.doorOutward[0]*Math.sin(angle),hinge[1]+(free[1]-hinge[1])*Math.cos(angle)+cfg.doorOutward[1]*Math.sin(angle)];
  const leftTop=swing(m,a),rightTop=swing(m,b),leftBottom=[n[0]+leftTop[0]-m[0],n[1]+leftTop[1]-m[1]],rightBottom=[n[0]+rightTop[0]-m[0],n[1]+rightTop[1]-m[1]];
  return[{source:[a,m,n,d],target:[a,leftTop,leftBottom,d]},{source:[m,b,c,n],target:[rightTop,b,c,rightBottom]}];
 }
 function doorInterior(amount){if(amount<=0)return;g.save();polygon(cfg.doorQuad);g.clip();g.fillStyle='#080d14';g.fillRect(50,120,60,70);g.fillStyle='rgba(190,126,54,.14)';g.fillRect(61,168,36,11);g.restore();}
 function doorLeaves(amount,only){
  if(amount<=0)return;
  // Swing around the jambs into the foreground, as in the reference. The
  // open panels extend outside the doorway instead of being cut off there.
  for(const [i,panel]of doorPanels(amount).entries())if(only===undefined||only===i)paintDoorPanel(panel.source,panel.target,Math.sin(amount*Math.PI/2)*.12);
 }
 function shadow(x,y,rx=8,ry=2.5){g.fillStyle='rgba(4,9,14,.32)';g.beginPath();g.ellipse(Math.round(x),Math.round(y),rx,ry,0,0,Math.PI*2);g.fill();}
 function walkSprite(p,moving,d){const back=p.dy<0,frames=back?DATA.walk.up:DATA.walk.down,f=moving?frames[Math.floor(d/DATA.motion.pixelsPerPose)%frames.length]:(back?DATA.idleUp:DATA.idleDown),im=IM[f.key],size=f.draw_size||[im.width,im.height];poseKey=f.key;g.save();g.translate(Math.round(p.x),Math.round(p.y));if(p.dx>0)g.scale(-1,1);g.imageSmoothingEnabled=true;g.drawImage(im,-f.anchor_feet[0],-f.anchor_feet[1],...size);g.restore();}
 function drawPete(){
  if(time>=times.close)return;const d=distance(),p=along(cfg.route,d),moving=(time>=times.walk&&time<times.opening-cfg.doorPause)||(time>=times.enter&&time<times.close),q=cfg.doorQuad,threshold=q[3][1]+(p.x-q[3][0])*(q[2][1]-q[3][1])/(q[2][0]-q[3][0]),inward=clamp((threshold-p.y)/8);
  g.save();if(inward>0){polygon(q);g.clip();g.globalAlpha=1-inward;}shadow(p.x,p.y);walkSprite(p,moving,d);g.restore();
 }
 function drawDog(){
  const d=dogTravel,p=along(dogPath,d),walking=dogMoving,view=walking?(p.dy<0?'back':'front'):'front',family=DATA.calmAnimals.species.dog[view],motion=DATA.calmAnimals.motion.dog;
  let key=walking?family.walk[Math.floor(d/motion.pixelsPerPose)%family.walk.length]:family.stand;dogMode=walking?'walking':'standing';
  if(time>=times.bath&&!walking&&dogTravel>=dogLength-.01){let t=dogRestTime%cfg.dogRest.reduce((sum,f)=>sum+f.hold,0);for(const frame of cfg.dogRest){if(t<frame.hold){key=frame.key;dogMode=frame.state;break;}t-=frame.hold;}}
  dogPoseKey=key;const f=DATA.calmAnimals.frames[key],low=dogMode==='lying'||dogMode==='belly_up',lower=low||['lowering','rising','rolling_over','rolling_back'].includes(dogMode);
  shadow(p.x-(low?4:lower?2:0),p.y,low?12:lower?10:8,low?2:2.5);g.save();g.translate(Math.round(p.x),Math.round(p.y));if(walking&&p.dx>0)g.scale(-1,1);g.drawImage(IM[key],-f.anchor[0],-f.anchor[1]);g.restore();
 }
 function bathFrame(){let t=Math.max(0,time-times.bath)%cfg.bathFrames.reduce((sum,f)=>sum+f.hold,0);for(const f of cfg.bathFrames){if(t<f.hold)return f;t-=f.hold;}return cfg.bathFrames[0];}
 function jumpPosition(){const t=clamp((time-times.jump)/cfg.jump.duration);return{x:mix(cfg.jump.from[0],cfg.poolPoint[0],t),y:mix(cfg.jump.from[1],cfg.poolPoint[1],t),height:4*cfg.jump.height*t*(1-t),progress:t};}
 function drawJump(){
  if(time<times.jump||time>=times.land)return;const p=jumpPosition(),f=cfg.jump.frames[Math.min(2,Math.floor(p.progress*3))];poseKey=f.key;
  shadow(p.x,p.y,7,2);g.drawImage(IM[f.key],Math.round(p.x)-f.anchor[0],Math.round(p.y-p.height)-f.anchor[1]);
  // The pool-side exit is behind the hut. Its roof hides the beginning of
  // the hop, so Pete emerges continuously rather than appearing at the pool.
  g.save();polygon(cfg.hutOccluder);g.clip();g.drawImage(background,0,0);g.restore();
 }
 function drawBath(){
  if(time<times.land)return;const f=bathFrame(),[x,y]=cfg.poolPoint,t=clamp((time-times.land)/cfg.jump.landing),sink=time<times.bath?Math.sin(t*Math.PI)*4:0,anchor=mix(34,f.anchor[1],clamp(t*2));poseKey=f.key;g.save();polygon(cfg.poolPolygon);g.clip();g.beginPath();g.rect(0,0,W,y+2);g.clip();g.drawImage(IM[f.key],Math.round(x)-f.anchor[0],Math.round(y+sink-anchor));g.restore();
  g.save();g.globalAlpha=.28;g.drawImage(background,x-18,y,36,3,x-18,y,36,3);g.restore();

 }
 function steam(){
  // Stagger two plumes per vent so the spring always gives off steam.
  for(const [i,wisp]of cfg.steam.entries())for(let layer=0;layer<2;layer++){
   const t=(time/wisp.period+wisp.offset+layer*.5)%1,a=Math.sin(t*Math.PI),x=wisp.source[0]+Math.sin(t*5+i)*3+t*3,y=wisp.source[1]-t*35;
   g.save();g.lineCap='round';g.beginPath();g.moveTo(x,y);g.bezierCurveTo(x+6,y-7,x-6,y-15,x+2,y-23);
   g.strokeStyle='rgba(216,231,227,'+(a*.11)+')';g.lineWidth=8+t*4;g.stroke();
   g.strokeStyle='rgba(230,240,235,'+(a*.24)+')';g.lineWidth=2.5+t;g.stroke();g.restore();
  }
 }
 function draw(){prepareBackground();g.drawImage(background,0,0);water();steam();const open=doorAmount();doorInterior(open);doorLeaves(open);drawJump();drawBath();drawPete();drawDog();if(phase()==='entering_hut')doorLeaves(open,1);}
 function status(){const d=distance(),p=along(cfg.route,d),dog=along(dogPath,dogTravel);return{started,time,phase:phase(),settled:time>=times.bath,settledAt:times.bath,doorOpen:doorAmount(),doorPanels:doorPanels(doorAmount()).map(p=>p.target),fade:0,sounds:cues,rendering:'night_background_and_game_sprites',videoPlayback:false,pete:{x:p.x,y:p.y,hiddenInHut:time>=times.close&&time<times.jump,pose:poseKey},jump:jumpPosition(),bathPosition:[...cfg.poolPoint],dog:{x:dog.x,y:dog.y,waiting:dogTravel>=dogLength-.01,pose:dogPoseKey,activity:dogMode,restTime:dogRestTime}};}
 /* ==== POLLUX WATER ANIMATION v4 — begin (additive, visuals only; no save, audio, or sprite changes) ====
    Animates the hot spring pool and the background river by recolouring only the
    water-coloured pixels of the existing background inside cfg.poolPolygon and
    cfg.riverPolygon. Pool: stepped at 8 fps. River: every game frame, eased 5-shade fades, 1 px drift steps.
    To remove: delete this block and the single "water();" call in draw(). */
 let waterRegions=null,waterStep=-1,waterFrames=0;
 const waterHash=n=>{n=(n^61)^(n>>>16);n=Math.imul(n,9);n^=n>>>4;n=Math.imul(n,0x27d4eb2d);n^=n>>>15;return(n>>>0)/4294967296;};
 const waterMix=(c,t,k)=>[c[0]+(t[0]-c[0])*k,c[1]+(t[1]-c[1])*k,c[2]+(t[2]-c[2])*k];
 function buildWater(){
  const src=background.getContext('2d').getImageData(0,0,W,H).data;
  waterRegions=[['pool',cfg.poolPolygon],['river',cfg.riverPolygon]].filter(r=>Array.isArray(r[1])&&r[1].length>2).map(([kind,poly])=>{
   const x0=Math.max(0,Math.floor(Math.min(...poly.map(p=>p[0])))),y0=Math.max(0,Math.floor(Math.min(...poly.map(p=>p[1])))),x1=Math.min(W,Math.ceil(Math.max(...poly.map(p=>p[0])))),y1=Math.min(H,Math.ceil(Math.max(...poly.map(p=>p[1])))),w=x1-x0,h=y1-y0;
   const layer=document.createElement('canvas');layer.width=w;layer.height=h;const q=layer.getContext('2d',{willReadFrequently:true});q.beginPath();poly.forEach(([x,y],i)=>i?q.lineTo(x-x0,y-y0):q.moveTo(x-x0,y-y0));q.closePath();q.fill();
   const inside=q.getImageData(0,0,w,h).data,pixels=[];
   for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*w+x)*4;if(inside[i+3]<128)continue;const o=((y+y0)*W+x+x0)*4,r=src[o],gr=src[o+1],b=src[o+2];if(b>r+25&&b>=gr-12)pixels.push([i,x+x0,y+y0,r,gr,b]);}
   q.clearRect(0,0,w,h);return{kind,x0,y0,layer,q,image:q.createImageData(w,h),pixels};
  });
 }
 function shadePool(px,t){
  const [,x,y,r,gr,b]=px,base=[r,gr,b],light=(r+gr+b)/3;let c=null;
  // Slow interfering swells give soft, blocky caustic patches on the pale water.
  const wave=Math.sin(x*.23+y*.51-t*2.1)+Math.sin(x*.12-y*.33+t*1.4);
  if(wave>1.5)c=waterMix(base,[240,252,255],.55);else if(wave<-1.55)c=waterMix(base,[92,168,224],.38);
  // Rings: gentle bubbling over each steam vent, plus Pete's ripples while he soaks.
  const rings=cfg.steam.map((s,i)=>({x:s.source[0],y:s.source[1]+4,period:2.9+i*.4,offset:i*.37,max:13}));
  if(time>=times.land)rings.push({x:cfg.poolPoint[0],y:cfg.poolPoint[1]+2,period:2.3,offset:0,max:30},{x:cfg.poolPoint[0],y:cfg.poolPoint[1]+2,period:2.3,offset:.5,max:30});
  for(const ring of rings){const p=(t/ring.period+ring.offset)%1,radius=2+p*ring.max,d=Math.hypot(x-ring.x,(y-ring.y)*2.2);if(Math.abs(d-radius)<.8&&p<.85)c=waterMix(c||base,[58,138,204],Math.min(.75,1.05*(1-p)));else if(Math.abs(d-radius+1.7)<.65&&p<.75)c=waterMix(c||base,[248,254,255],.8*(1-p));}
  // Sparse twinkles on the brightest water.
  if(light>185&&((waterHash(x*977+y*131)+t*.45)%1)<.012)c=[246,254,255];
  return c;
 }
 // River v4: dense, thin, broken ripple lines (4-11 px) along the current. Each line eases in
 // and out where it is (sine fade, 5 shades between the river's own colour and the
 // peak); the whole texture drifts downstream exactly 1 px at a time at an even
 // cadence (3.75 px/s). Glints ease in and out in place. Per-pixel constants and
 // colour ramps are cached, and the river redraws on every game frame.
 const RIVER_DRIFT=3.75,RIVER_LEVELS=5,GLINT_LEVELS=5;
 function prepareRiver(region){
  const n=region.pixels.length,ramp=new Uint8Array(n*(RIVER_LEVELS*2+GLINT_LEVELS)*3),meta=new Float32Array(n*6);
  const tint=(k,base,target,amount,levels)=>{for(let l=1;l<=levels;l++){const c=waterMix(base,target,amount*l/levels),o=k+(l-1)*3;ramp[o]=Math.round(c[0]);ramp[o+1]=Math.round(c[1]);ramp[o+2]=Math.round(c[2]);}};
  region.pixels.forEach(([,x,y,r,gr,b],i)=>{
   const base=[r,gr,b],k=i*(RIVER_LEVELS*2+GLINT_LEVELS)*3,v=-x*.29+y*.96,row=Math.floor(v),lane=row>>1;
   tint(k,base,[206,246,246],.62,RIVER_LEVELS);tint(k+RIVER_LEVELS*3,base,[0,36,54],.5,RIVER_LEVELS);tint(k+RIVER_LEVELS*6,base,[226,252,252],.85,GLINT_LEVELS);
   const m=i*6;meta[m]=x*.96+y*.29;meta[m+1]=lane;meta[m+2]=row&1;meta[m+3]=6+Math.floor(waterHash(lane*613+7)*8);meta[m+4]=waterHash(lane*7919+3)*60;meta[m+5]=waterHash(x*389+y*1543)<.05?waterHash(x*211+y*733):-1;
  });
  region.ramp=ramp;region.meta=meta;region.riverTime=null;
 }
 function paintRiver(region,t){
  if(!region.meta)prepareRiver(region);
  const data=region.image.data,meta=region.meta,ramp=region.ramp,stride=(RIVER_LEVELS*2+GLINT_LEVELS)*3,shift=Math.floor(t*RIVER_DRIFT),frac=t*RIVER_DRIFT-shift;data.fill(0);
  for(let i=0;i<region.pixels.length;i++){
   const m=i*6,u=meta[m]-shift,lane=meta[m+1],len=meta[m+3],cell=u+meta[m+4],seg=Math.floor(cell/len),pos=cell-seg*len,vis=len-2-Math.floor(waterHash(lane*271+9)*2),id=lane*4099+seg,kind=waterHash(id*53+11);let o=-1;
   // Sub-step edge blending: between 1 px steps the downstream end pixel fades in and the upstream end fades out.
   const cover=pos<1?1-frac:pos<vis?1:pos<vis+1?frac:0;
   // Odd rows only light up for occasional two-pixel-thick pairs.
   if(cover>0&&(!meta[m+2]||kind<.22)){
    const p=(t/(1.3+waterHash(id*31+1)*1.4)+waterHash(id*17+5))%1;
    if(p<.46){const level=Math.round(Math.sin(Math.PI*p/.46)*RIVER_LEVELS*cover);if(level>0)o=i*stride+(kind<.72?0:RIVER_LEVELS*3)+(level-1)*3;}
   }
   const glint=meta[m+5];
   if(glint>=0){const q=(glint+t/2.6)%1;if(q<.14){const level=Math.round(Math.sin(Math.PI*q/.14)*GLINT_LEVELS);if(level>0)o=i*stride+RIVER_LEVELS*6+(level-1)*3;}}
   if(o<0)continue;const d=region.pixels[i][0];data[d]=ramp[o];data[d+1]=ramp[o+1];data[d+2]=ramp[o+2];data[d+3]=255;
  }
  region.q.putImageData(region.image,0,0);
 }
 function water(){
  if(!background)return;if(!waterRegions)buildWater();
  // The pool keeps its original 8 fps stepping; the river follows continuous game time.
  const step=Math.floor(time*8),t=step/8,poolDue=step!==waterStep;if(poolDue){waterStep=step;waterFrames++;}
  for(const region of waterRegions){
   if(region.kind==='pool'){if(poolDue){const data=region.image.data;data.fill(0);
    for(const px of region.pixels){const c=shadePool(px,t);if(!c)continue;const i=px[0];data[i]=Math.round(c[0]);data[i+1]=Math.round(c[1]);data[i+2]=Math.round(c[2]);data[i+3]=255;}
    region.q.putImageData(region.image,0,0);}}
   else if(region.riverTime!==time){region.riverTime=time;paintRiver(region,time);}
  }
  for(const region of waterRegions)g.drawImage(region.layer,region.x0,region.y0);
 }
 window.FarmWater={status:()=>({version:4,regions:waterRegions?waterRegions.map(r=>({kind:r.kind,pixels:r.pixels.length})):[],frames:waterFrames})};
 /* ==== POLLUX WATER ANIMATION v4 — end ==== */
 window.FarmSpring={begin,advance,draw,captureArrival,drawArrival,status,settle:()=>begin(true)};
})();

/* Complete private gratitude day. No sleep, bedtime or automatic next-day transition. */
(()=>{
 'use strict';
 const cfg=DATA.animalMotion,hooks=FarmActors.hooks,livingDraw=drawFarm,approvedWalk=walk,basePhase=phaseTo,baseGreet=greet,baseFinish=finishCare,baseRefresh=refreshStart,baseWaiting=mediaWaiting;
 const JOURNAL='hmGratitudeFarmJournal.v1',names=['cow','sheep','hen'],labels=['The cow','The sheep','The chicken'];
 // Mute immediately, including when an idle audio graph is not processing a
 // scheduled fade. It applies to both the original title and action effects.
 Sound.prototype.mute=function(){if(!this.ctx)return;this.gain.gain.cancelScheduledValues(0);this.gain.gain.value=muted?0:.5;};
 // The handoff maps a full circular glyph to '.'. Keep the native font,
 // but draw a period from its own comma's upper dot, without the tail.
 const nativeText=text,nativePlain=plain;
 dialogue=()=>{}; // This controller owns the dialogue area; omit the preview's old panel.
 plain=s=>nativePlain(s).replace(/…/g,'...');
 text=function(s,x,y){for(const ch of plain(s)){if(ch==='.')g.drawImage(FONT,98,79,2,2,Math.round(x)+2,Math.round(y)+9,2,2);else nativeText(ch,x,y);x+=8;}};
 wrap=function(s,width=44){const rows=[];let line='';for(let word of plain(s).trim().split(/\s+/)){if(!word)continue;if(line&&line.length+1+word.length>width){rows.push(line);line='';}while(word.length>width){rows.push(word.slice(0,width));word=word.slice(width);}if(word)line+=(line?' ':'')+word;}if(line||!rows.length)rows.push(line);return rows;};
 const today=()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');};
 const inheritedJoys=[...joys];let loadedJournal=false,reviewRecord=null,deleteDayId=null;
 let book={version:1,entries:[],draft:null,muted},stage='title',scene='farm',begun=false,tick=0,waterAt=0,afterCareAt=0,pendingJoy=null,menuIndex=0,viewIndex=0,diaryScroll=0,returnStage='spring',saveError='',springAt=0,lastTick=0,savedEntry=null,waterSoundCycle=-1,lastStep=0,springSounds=0,springStep=-1;
 try{const stored=JSON.parse(localStorage.getItem(JOURNAL));if(stored?.version===1&&Array.isArray(stored.entries)){book=stored;loadedJournal=true;book.entries=book.entries.filter(e=>e&&typeof e.id==='string'&&typeof e.date==='string'&&Array.isArray(e.joys)&&e.joys.length===3&&e.joys.every(j=>typeof j==='string'));}}catch{}
 // Start every launch with sound enabled; muting remains available this session.
 muted=false;book.muted=false;
 let bgmVolume=typeof book.bgmVolume==='number'&&Number.isFinite(book.bgmVolume)?Math.max(0,Math.min(1,book.bgmVolume)):1,farmTheme=null,farmThemeGain=null;
 function stopFarmTheme(){if(!farmTheme)return;const source=farmTheme;farmTheme=null;source.stop();source.disconnect();farmThemeGain?.disconnect();farmThemeGain=null;}
 function syncFarmTheme(){
  if(phase!=='farm'||scene!=='farm'){stopFarmTheme();return;}
  if(farmTheme||!engine?.ctx||!engine.buffers.farm_theme)return;
  const source=engine.ctx.createBufferSource();source.buffer=engine.buffers.farm_theme;source.loop=true;source.loopStart=0;source.loopEnd=source.buffer.duration;farmThemeGain=engine.ctx.createGain();farmThemeGain.gain.value=bgmVolume;source.connect(farmThemeGain);farmThemeGain.connect(engine.gain);farmTheme=source;
  source.onended=()=>{source.disconnect();if(farmTheme===source)farmTheme=null;};source.start();engine.events.push('farm_theme');
 }
 function syncSceneAudio(){syncFarmTheme();syncSpringAmbience();}
 let springAmbience=null;
 function stopSpringAmbience(){if(!springAmbience)return;const source=springAmbience;springAmbience=null;source.stop();source.disconnect();}
 function syncSpringAmbience(){
  if(phase!=='farm'||scene!=='spring'){stopSpringAmbience();return;}
  if(springAmbience||!engine?.ctx||!engine.buffers.spring_ambience)return;
  const source=engine.ctx.createBufferSource();source.buffer=engine.buffers.spring_ambience;source.loop=true;source.loopStart=0;source.loopEnd=source.buffer.duration;source.connect(engine.gain);springAmbience=source;
  source.onended=()=>{source.disconnect();if(springAmbience===source)springAmbience=null;};source.start();engine.events.push('spring_ambience');
 }
 const crateControls=[{delta:-.1,x:301,y:86,w:24,h:23},{delta:.1,x:318,y:76,w:24,h:23}],crateButtons=[];
 const crateStyle=document.createElement('style');crateStyle.textContent='#farmWindow .farm-volume-crate{position:absolute;z-index:3;margin:0;padding:0;border:0;background:transparent;box-shadow:none;color:transparent;cursor:pointer;clip-path:polygon(0 28%,50% 0,100% 26%,100% 78%,50% 100%,0 76%);touch-action:manipulation}#farmWindow .farm-volume-crate:focus-visible{background:#fff2}#farmWindow .farm-volume-crate[hidden]{display:none}';document.head.append(crateStyle);
 function refreshCrates(){for(let i=0;i<crateButtons.length;i++){const b=crateButtons[i],verb=i?'Increase':'Decrease';b.hidden=phase!=='farm'||scene!=='farm'||['diaryMenu','viewDiary','saving'].includes(stage);b.setAttribute('aria-label',verb+' music volume ('+Math.round(bgmVolume*100)+'%)');b.title=verb+' music volume — '+Math.round(bgmVolume*100)+'%';}}
 function changeBgm(delta){bgmVolume=Math.round(Math.max(0,Math.min(1,bgmVolume+delta))*10)/10;if(farmThemeGain){const at=engine.ctx.currentTime;farmThemeGain.gain.cancelScheduledValues(at);farmThemeGain.gain.setTargetAtTime(bgmVolume,at,.03);}book.bgmVolume=bgmVolume;try{persist();}catch{}refreshCrates();}
 for(const crate of crateControls){const b=document.createElement('button');b.type='button';b.className='farm-volume-crate';b.hidden=true;b.style.cssText='left:'+crate.x/W*100+'%;top:'+crate.y/H*100+'%;width:'+crate.w/W*100+'%;height:'+crate.h/H*100+'%;';b.onpointerdown=e=>e.preventDefault();b.onclick=e=>{e.preventDefault();e.stopPropagation();sound();changeBgm(crate.delta);};document.querySelector('.display').append(b);crateButtons.push(b);}

 function cancelDogVisit(){pendingAnimal=null;route=[];FarmActors.resetTrail();afterDogVisit();}
 function draft(){if(!book.draft||book.draft.date!==today()||!Array.isArray(book.draft.joys)||!Array.isArray(book.draft.done)){book.draft={id:Date.now().toString(36),date:today(),joys:loadedJournal?['','','']:[...inheritedJoys],done:[false,false,false]};}return book.draft;}
 const d=draft();joys=d.joys.map(j=>String(j||'').slice(0,120));joyIndex=Math.max(0,d.done.findIndex(v=>!v));
 function persist(){book.muted=muted;localStorage.setItem(JOURNAL,JSON.stringify(book));}
 remember=function(){const current=draft();current.joys=[...joys];book.muted=muted;try{persist();saveError='';}catch{saveError='Your browser could not save this entry. Export a backup.';}};
 const empty=document.createElement('canvas');empty.width=empty.height=1;IM.day_empty=empty;cfg.poses.day_empty={size:[1,1],anchor:[0,0]};
 document.title='Gratitude Farm';document.querySelector('h1').hidden=true;document.querySelector('.file').hidden=true;document.querySelector('#asset-status').hidden=true;
 const diaryButton=document.createElement('button'),backupButton=document.createElement('button');diaryButton.textContent='Diary';backupButton.textContent='Export diary';document.querySelector('nav').append(diaryButton,backupButton);
 function exportDiary(){const data={...book,draft:{...draft(),joys:[...joys]}},url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'})),a=document.createElement('a');a.href=url;a.download='Gratitude-Farm-Diary-'+today()+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
 backupButton.onclick=exportDiary;diaryButton.onclick=()=>openDiary();
 assetStatus=()=>{};
 mediaWaiting=()=>!FarmActors.status().ready||baseWaiting();
 refreshStart=function(){baseRefresh();if(phase==='title'){start.textContent=mediaWaiting()?'Preparing the farm…':titlePlayback?'Continue':'Start';start.disabled=mediaWaiting()||titleStarting;}else updateControls();};
 function updateControls(){
  refreshCrates();
  diaryButton.disabled=!FarmActors.status().ready||['approach','care','response','saving','entering','dogApproach','dogLoved'].includes(stage);backupButton.disabled=!FarmActors.status().ready;
  if(phase==='title')return;
  start.textContent=stage==='watering'?'Write a joy':stage==='joy'?'Log joy':stage==='diaryMenu'?'Write in diary':stage==='spring'?'New entry':'Continue';
  start.disabled=!['watering','joy','diaryMenu','spring'].includes(stage);input.hidden=stage!=='joy';
 }
 function panel(x,y,w,h){g.fillStyle='#896b43';g.fillRect(x,y,w,h);g.fillStyle='#ffefc5';g.fillRect(x+1,y+1,w-2,h-2);g.fillStyle='#f5dfb3';g.fillRect(x+2,y+2,w-4,h-4);}
 function message(lines){panel(8,211,368,72);lines.slice(0,4).forEach((line,i)=>text(line,16,217+i*15));}
 function drawHud(){
  const date=new Date(),days=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'],hours=date.getHours(),day=date.getDate()+' '+days[date.getDay()],clock=(hours<12?'AM':'PM')+' '+(hours%12||12)+':'+String(date.getMinutes()).padStart(2,'0');
  panel(295,7,82,32);text(day,295+(82-plain(day).length*8)/2,10);text(clock,295+(82-plain(clock).length*8)/2,24);
 }
 function makeIcons(){
  // Use the owner's glossy red shape in both the care reaction and XP chrome.
  // Ignore effectively invisible alpha noise when framing, then retain padding.
  const source=IM.glossy_heart,scan=document.createElement('canvas');scan.width=source.width;scan.height=source.height;const q=scan.getContext('2d');q.drawImage(source,0,0);
  const pixels=q.getImageData(0,0,scan.width,scan.height).data;let left=scan.width,top=scan.height,right=0,bottom=0;
  for(let y=0;y<scan.height;y++)for(let x=0;x<scan.width;x++)if(pixels[(y*scan.width+x)*4+3]>16){left=Math.min(left,x);top=Math.min(top,y);right=Math.max(right,x+1);bottom=Math.max(bottom,y+1);}
  const pad=12,w=right-left+pad*2,h=bottom-top+pad*2,glyph=document.createElement('canvas');glyph.width=144;glyph.height=Math.round(144*h/w);const shade=glyph.getContext('2d');shade.imageSmoothingEnabled=true;shade.imageSmoothingQuality='high';shade.drawImage(source,left-pad,top-pad,w,h,0,0,glyph.width,glyph.height);IM.heartGlyph=glyph;
  const c=document.createElement('canvas');c.width=22;c.height=20;const cxHeart=c.getContext('2d'),scale=Math.min(20/glyph.width,18/glyph.height),dw=glyph.width*scale,dh=glyph.height*scale;cxHeart.imageSmoothingEnabled=true;cxHeart.imageSmoothingQuality='high';cxHeart.drawImage(glyph,(c.width-dw)/2,(c.height-dh)/2,dw,dh);IM.heart=c;
  window.dispatchEvent(new Event('farm-icons-ready'));
  const cursor=document.createElement('canvas');cursor.width=14;cursor.height=18;const cx=cursor.getContext('2d');cx.drawImage(IM.day_diary_ui,8,48,14,18,0,0,14,18);const px=cx.getImageData(0,0,14,18);for(let i=0;i<px.data.length;i+=4){const r=px.data[i],green=px.data[i+1],b=px.data[i+2];px.data[i+3]=b>r*1.1||(r>180&&Math.max(r,green,b)-Math.min(r,green,b)<28)?255:0;}cx.putImageData(px,0,0);IM.day_cursor=cursor;
 }
 const oldActor=actor;actor=function(key,anchor,x,y,flip){if(key==='heart')anchor=[IM.heart.width/2,IM.heart.height];oldActor(key,anchor,x,y,flip);};
 function enterWatering(){
  stopSpringAmbience();FarmActors.reset();FarmActors.place('cow',226,134);FarmActors.place('sheep',207,183);FarmActors.place('hen',184,211);[farmer.x,farmer.y]=DATA.wateringPosition.feet;farmer.facing='SW';farmer.flip=false;farmer.moving=false;FarmActors.placeDog(158,148);FarmActors.resetTrail();scene='farm';stage='watering';waterAt=tick;waterSoundCycle=-1;lastStep=0;pendingJoy=null;care=null;reaction=null;route=[];keys.clear();
  const current=draft();joys=current.joys.map(j=>String(j||'').slice(0,120));joyIndex=current.done.findIndex(v=>!v);if(joyIndex<0)joyIndex=2;input.value=joys[joyIndex];setHelp('Pete is watering the tomatoes. Start typing a joy whenever you are ready.');updateControls();
  if(current.done.every(Boolean))diaryMenu();syncSceneAudio();
 }
 function focusJoy(){
  if(stage!=='joy'||phase!=='farm'||!document.hasFocus()||document.querySelector('main').hidden)return;
  route=[];keys.clear();farmer.moving=false;input.focus({preventScroll:true});
 }
 function beginJoy(){stage='joy';hooks.petePose=null;input.value=joys[joyIndex];input.hidden=false;setHelp('Joy '+(joyIndex+1)+' of 3. Write a joy, then press Enter to visit '+labels[joyIndex].toLowerCase()+'.');updateControls();focusJoy();}
 // Saved-day visits change only the scene; they never create or re-log a day.
 const farmhouse=[[24,57],[118,0],[145,16],[176,51],[176,108],[160,125],[79,128],[34,105]];let farmReturn=null;
 function hitBuilding(points,x,y){let hit=false;for(let i=0,j=points.length-1;i<points.length;j=i++){const a=points[i],b=points[j];if((a[1]>y)!==(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])hit=!hit;}return hit;}
 function savedDay(){return savedEntry&&book.entries.find(e=>e.id===savedEntry.id);}
 function farmVisit(){stage='spring';hooks.petePose=null;input.hidden=true;setHelp('Day saved. Click the farmhouse to return to the hot spring.');updateControls();}
 function afterDogVisit(){if(scene==='farm'&&savedDay())farmVisit();else beginJoy();}
 function visitFarm(){
  if(scene!=='spring'||stage!=='spring'||(!savedDay()&&!farmReturn))return;
  const back=farmReturn;farmReturn=null;
  FarmActors.reset();farmer.x=158;farmer.y=137;if(!allowed(farmer.x,farmer.y)){farmer.x=187;farmer.y=164;}farmer.facing='SW';farmer.flip=false;FarmActors.placeDog(farmer.x+18,farmer.y+10);FarmActors.resetTrail();
  scene='farm';care=null;pendingJoy=null;reaction=null;animals.forEach(a=>{a.carried=false;});
  if(back&&back.stage!=='spring'){savedEntry=back.savedEntry&&book.entries.find(e=>e.id===back.savedEntry.id)||null;const next=draft().done.findIndex(v=>!v);if(next<0)diaryMenu();else{joyIndex=next;beginJoy();}}else farmVisit();
  syncSceneAudio();if(stage==='joy')focusJoy();else canvas.focus();
 }
 function returnToSpring(){
  const entry=savedDay()||book.entries.at(-1);if(scene!=='farm'||!entry)return;
  farmReturn={stage:stage==='saving'?'spring':stage,savedEntry};animals.forEach(a=>{a.carried=false;});FarmSpring.captureArrival();goSpring(entry);canvas.focus();
 }
 function goSpring(entry,resume=false){savedEntry=entry;scene='spring';stage=resume?'spring':'entering';springAt=tick;springSounds=0;springStep=-1;FarmSpring.begin(resume);syncSceneAudio();hooks.petePose=null;care=null;pendingAnimal=null;route=[];keys.clear();farmer.moving=false;input.hidden=true;setHelp(resume?'Day saved. Click the hut to visit the farm, or rest here as long as you like.':'Your day is saved. Pete is heading into the hot spring.');updateControls();}
 phaseTo=function(value){basePhase(value);if(value==='farm'){if(!begun){begun=true;const existing=book.entries.find(e=>e.id===draft().id&&e.date===today());if(existing)goSpring(existing,true);else enterWatering();}else if(scene==='spring'){FarmSpring.settle();stage='spring';updateControls();}else if(savedDay())farmVisit();else beginJoy();}else{stage='title';pendingJoy=null;hooks.petePose=null;animals.forEach(a=>{a.carried=false;});}syncSceneAudio();refreshCrates();};
 walk=function(dt){if(phase!=='farm'||scene==='spring'||['diaryMenu','viewDiary','saving','response'].includes(stage)){farmer.moving=false;return;}approvedWalk(dt);};
 function interrupt(){
  if(['dogApproach','dogLoved'].includes(stage)){cancelDogVisit();return;}
  if(stage==='watering'){beginJoy();return;}
  if(stage==='approach'||stage==='care'){if(care?.animal)care.animal.carried=false;care=null;route=[];pendingAnimal=null;pendingJoy=null;hooks.petePose=null;beginJoy();}
 }
 logJoy=function(){
  if(stage==='watering'){beginJoy();input.focus();return;}
  if(stage==='diaryMenu'){saveDay();return;}
  if(stage==='spring'){newEntry();return;}
  if(stage!=='joy')return;
  const value=input.value.trim();if(!value){input.focus();setHelp('Write one small joy before visiting the animal.');return;}
  joys[joyIndex]=value.slice(0,120);draft().joys=[...joys];remember();pendingJoy=joyIndex;stage='approach';input.blur();canvas.focus();visit(animals.find(a=>a.id===names[joyIndex]));setHelp('Pete is visiting '+labels[joyIndex].toLowerCase()+'.');updateControls();
  engine?.play('menu_select',.4);
 };
 greet=function(a){
  if(a.id==='dog'){farmer.moving=false;farmer.facing=a.x>farmer.x?'SE':'SW';farmer.flip=a.x>farmer.x;finishCare(a);return;}
  if(a.id.startsWith('hen')){care={kind:'hen',animal:a,elapsed:0,frame:0,played:false};farmer.facing=a.x>farmer.x?'SE':'SW';farmer.flip=a.x>farmer.x;stage=pendingJoy!==null?'care':stage;return;}
  baseGreet(a);if(pendingJoy!==null)stage='care';
 };
 finishCare=function(a){
  a.carried=false;baseFinish(a);
  if(a.id==='dog'){FarmActors.resetTrail();stage='dogLoved';afterCareAt=tick;setHelp('A little love for the dog.');updateControls();return;}
  if(pendingJoy!==null&&a.id===names[pendingJoy]){draft().done[pendingJoy]=true;draft().joys=[...joys];remember();pendingJoy=null;stage='response';afterCareAt=tick;setHelp('A joy remembered.');updateControls();}
 };
 function saveDay(){
  if(stage!=='diaryMenu'||!draft().done.every(Boolean)||!joys.every(j=>j.trim()))return;
  const current=draft(),entry={id:current.id,date:current.date,joys:[...joys],savedAt:new Date().toISOString()};
  const previousEntries=book.entries,previousLast=book.lastEntryId;book.entries=[...book.entries.filter(e=>e.id!==entry.id),entry];book.lastEntryId=entry.id;
  try{persist();engine?.play('menu_select',.4);saveError='';stage='saving';savedEntry=entry;afterCareAt=tick;setHelp('Day written in the diary.');updateControls();}
  catch{book.entries=previousEntries;book.lastEntryId=previousLast;saveError='Could not save. Export a backup, then retry.';setHelp(saveError);}
 }
 function newEntry(){book.draft={id:Date.now().toString(36),date:today(),joys:['','',''],done:[false,false,false]};savedEntry=null;farmReturn=null;joys=['','',''];joyIndex=0;remember();enterWatering();}
 function openDiary(){if(!FarmActors.status().ready)return;if(phase==='title')enterFarm();returnStage=stage;reviewRecord=null;deleteDayId=null;diaryScroll=0;viewIndex=Math.max(0,book.entries.length-1);stage='viewDiary';input.blur();input.hidden=true;keys.clear();route=[];farmer.moving=false;updateControls();diaryHelp();canvas.focus();}
 function closeDiary(){reviewRecord=null;deleteDayId=null;stage=returnStage;input.hidden=stage!=='joy';updateControls();if(stage==='joy')focusJoy();else canvas.focus();}
 function diaryHelp(){setHelp(reviewRecord?'Review today: Up/Down to scroll. Esc returns.':'Diary: Left/Right for days, Up/Down to scroll. Delete removes the viewed saved day; Esc returns.');}
 function requestDeleteDay(){
  const record=!reviewRecord&&book.entries[viewIndex];if(!record)return;
  deleteDayId=record.id;setHelp('Delete '+record.date+'? Enter deletes this saved day; Esc keeps it.');
 }
 function deleteViewedDay(){
  if(!deleteDayId||reviewRecord)return;const id=deleteDayId,record=book.entries.find(e=>e.id===id);deleteDayId=null;if(!record)return;
  const previous=book,resetDraft=book.draft?.id===id,entries=book.entries.filter(e=>e.id!==id);book={...book,entries};
  if(book.lastEntryId===id){if(entries.length)book.lastEntryId=entries.at(-1).id;else delete book.lastEntryId;}
  // A deleted completed day must not return through its matching saved draft.
  // A separate unfinished draft is retained exactly as it was.
  if(resetDraft)book.draft={id:Date.now().toString(36),date:today(),joys:['','',''],done:[false,false,false]};
  try{persist();}catch{book=previous;saveError='Could not delete. Your saved day is still here.';setHelp(saveError);return;}
  if(savedEntry?.id===id)savedEntry=null;
  if(resetDraft){joys=['','',''];joyIndex=0;input.value='';if(returnStage==='diaryMenu')returnStage='joy';}
  viewIndex=Math.max(0,Math.min(viewIndex,entries.length-1));diaryScroll=0;saveError='';setHelp('Day deleted. Left/Right: days. Esc: return.');updateControls();
 }
 function diaryMenu(){stage='diaryMenu';menuIndex=0;keys.clear();route=[];care=null;input.hidden=true;setHelp('Choose Write in diary to save the day and retire to the hot spring.');updateControls();}
 function updateDay(now,dt){
  tick+=dt;syncSceneAudio();hooks.petePose=null;hooks.waiting=stage==='joy';hooks.busy=['diaryMenu','viewDiary','response','saving'].includes(stage);
  if(farmer.moving&&scene==='farm'){const step=Math.floor(farmer.distance/(DATA.motion.pixelsPerPose*4));if(step!==lastStep){engine?.play('step',.18);lastStep=step;}}
  if(stage==='watering'){
   const t=(tick-waterAt)%cfg.watering.cycleDuration,index=Math.min(cfg.waterFrames.length-1,Math.floor(t/cfg.watering.frameDuration));hooks.petePose={...cfg.waterFrames[index],flip:false};
   const cycle=Math.floor((tick-waterAt)/cfg.watering.cycleDuration);if(t>=cfg.watering.soundAt&&cycle!==waterSoundCycle){engine?.play('watering',.4);waterSoundCycle=cycle;}
   if(tick-waterAt>=cfg.watering.cycleDuration*3)beginJoy();
  }
  if(care?.kind==='hen'){
   care.elapsed+=dt;const t=care.elapsed;care.animal.carried=true;
   const index=t<.2?0:t<.4?1:t<1.25?2:t<1.45?3:t<1.65?2:1;care.frame=index;hooks.petePose={...cfg.pickupFrames[index],flip:farmer.flip};
   if(!care.played){engine?.play('chicken_pickup',.45);care.played=true;}
   if(t>1.95){const a=care.animal;care=null;hooks.petePose=null;engine?.play('set_down',.4);finishCare(a);}
  }
  if(stage==='dogApproach'&&!route.length&&!pendingAnimal&&!care)afterDogVisit();
  if(stage==='dogLoved'&&tick-afterCareAt>1.2)afterDogVisit();
  if(stage==='approach'&&!route.length&&!pendingAnimal&&!care){pendingJoy=null;beginJoy();setHelp('Try that visit again. Your joy is still here.');}
  if(stage==='response'&&tick-afterCareAt>1.1){const next=draft().done.findIndex(v=>!v);if(next<0)diaryMenu();else{joyIndex=next;beginJoy();}}
  if(stage==='saving'&&tick-afterCareAt>.7)goSpring(savedEntry);
  if(scene==='spring'){
   FarmSpring.advance(dt);const spring=FarmSpring.status();springSounds=spring.sounds;
   if(stage==='entering'&&spring.settled){stage='spring';setHelp('Day saved. Click the hut to visit the farm, or rest here as long as you like.');updateControls();}
  }

 }
 hooks.onFrame=updateDay;
 function renderFarmUI(now){
  drawHud();refreshCrates();
  if(stage==='watering'){message(['A quiet start to the day.','Pete waters the tomatoes.','Press Enter when you are ready to write.']);}
  else if(stage==='joy'){
   const lines=wrap(input.value||'What made today a little brighter?',43);message(['Joy '+(joyIndex+1)+' of 3  /  '+labels[joyIndex],...lines.slice(-3)]);
   if(document.activeElement===input&&Math.floor(now/500)%2===0){const line=lines.at(-1)||'';g.fillStyle='#49351e';g.fillRect(Math.min(362,16+line.length*8),232+Math.min(2,lines.length-1)*15,1,11);}
  }else if(['dogApproach','dogLoved'].includes(stage)){message([stage==='dogApproach'?'A little company.':'A little love, just because.',stage==='dogLoved'?'Whenever you are ready, write your next joy.':'Pete walks over to say hello.']);}
  else if(stage==='approach'||stage==='care'){message([stage==='approach'?'A little visit.':'A little care.',care?.kind==='hen'?'Pick her up, gently set her down.':'Pete spends a moment with '+labels[joyIndex].toLowerCase()+'.']);}
  else if(stage==='response'){message(['A joy remembered.']);}
  else if(stage==='saving'){message(['Writing in the diary…','Your day will be waiting here.']);}
  if(stage==='diaryMenu')drawDiaryMenu();else if(stage==='viewDiary')drawDiary();
 }
 function drawDiaryMenu(){
  g.fillStyle='rgba(0,0,0,.18)';g.fillRect(0,0,W,H);panel(17,18,245,107);text('Diary',29,25);['Write in diary','Review the three joys','Return to farm'].forEach((s,i)=>text(s,42,48+i*23));g.drawImage(IM.day_cursor,23,44+menuIndex*23);panel(8,211,368,66);text(saveError?'Save failed. Export a backup, then retry.':'Write today, then rest in the hot spring.',16,219);text('Up/Down: choose   Enter: select',16,240);text('Esc: return',16,255);
 }
 function drawDiary(){
  g.fillStyle='rgba(0,0,0,.25)';g.fillRect(0,0,W,H);panel(14,15,356,259);
  const record=reviewRecord||book.entries[viewIndex];text(record?'Diary  /  '+record.date:'Diary',26,23);
  if(!record){text('No saved days yet.',26,53);text('Your three joys will be kept here.',26,73);}else{const lines=record.joys.flatMap((joy,i)=>[(i+1)+'. '+labels[i],...wrap(joy,41),'']);diaryScroll=Math.max(0,Math.min(diaryScroll,Math.max(0,lines.length-12)));lines.slice(diaryScroll,diaryScroll+12).forEach((line,i)=>text(line,26,47+i*15));}
  text('Left/Right: days  Up/Down: scroll',26,249);text(record&&!reviewRecord?'Delete: remove day   Esc: return':'Esc: return',26,261);
  if(deleteDayId){g.fillStyle='rgba(0,0,0,.35)';g.fillRect(0,0,W,H);panel(30,86,324,106);text('Delete '+record.date+'?',44,98);text('Removes all three saved joys.',44,120);text('Enter: delete this day',44,146);text('Esc: keep this day',44,168);}
 }
 function drawSpring(now){
  FarmSpring.draw();drawHud();const spring=FarmSpring.status();
  if(stage==='spring'&&spring.time<spring.settledAt+4)message(['Day saved.','Rest here as long as you like.']);
  if(stage==='viewDiary')drawDiary();
  FarmSpring.drawArrival();
 }

 drawFarm=function(now){
  if(scene==='spring'){const dt=lastTick?Math.min(.05,(now-lastTick)/1000):0;lastTick=now;updateDay(now,dt);drawSpring(now);return;}
  lastTick=now;livingDraw(now);if(scene==='spring')drawSpring(now);else{renderFarmUI(now);if(stage==='saving')FarmSpring.captureArrival();}
 };
 const oldClick=canvas.onclick;
 canvas.onclick=function(e){
  if(phase==='title'){oldClick(e);return;}
  const box=canvas.getBoundingClientRect(),x=(e.clientX-box.left)*W/box.width,y=(e.clientY-box.top)*H/box.height;
  if(stage==='diaryMenu'){if(x>=17&&x<=262&&y>=44&&y<115){menuIndex=Math.max(0,Math.min(2,Math.floor((y-44)/23)));chooseMenu();}return;}
  if(stage==='viewDiary'){if(deleteDayId){deleteDayId=null;diaryHelp();}else closeDiary();return;}if(scene==='spring'){if(hitBuilding(DATA.springScene.hutOccluder,x,y))visitFarm();return;}
  if(hitBuilding(farmhouse,x,y)){if(savedDay()||book.entries.length)returnToSpring();else setHelp('Write a day in the diary before visiting the hot spring.');return;}
  const dog=animals.find(a=>a.id==='dog');
  if(dog&&Math.abs(dog.x-x)<dog.radius+6&&y<dog.y+7&&y>dog.y-IM[dog.key].height){if(['watering','joy','spring'].includes(stage)){interrupt();stage='dogApproach';pendingJoy=null;keys.clear();visit(dog);updateControls();}return;}
  interrupt();if(y>=211){input.focus();return;}oldClick(e);
 };
 function chooseMenu(){if(menuIndex===0)saveDay();else{engine?.play('menu_select',.4);if(menuIndex===1){returnStage='diaryMenu';stage='viewDiary';diaryScroll=0;reviewRecord={date:draft().date,joys:[...joys]};}else beginJoy();}}
 document.addEventListener('keydown',e=>{
  if(phase==='title'||e.target.closest?.('.farm-volume-crate'))return;
  if((stage==='watering'||stage==='joy')&&(e.target===canvas||e.target===document.body)&&!e.isComposing){
   const typing=!e.ctrlKey&&!e.metaKey&&!e.altKey&&(e.key.length===1||e.key==='Dead');
   const pasting=!e.altKey&&((e.key.toLowerCase()==='v'&&(e.ctrlKey||e.metaKey))||(e.key==='Insert'&&e.shiftKey));
   if(typing||pasting){if(stage==='watering')beginJoy();focusJoy();e.stopImmediatePropagation();return;}
  }
  if(stage==='diaryMenu'){if(e.key==='ArrowUp'||e.key==='ArrowDown'){menuIndex=(menuIndex+(e.key==='ArrowUp'?2:1))%3;engine?.play('menu_cursor',.3);}else if(e.key==='Enter')chooseMenu();else if(e.key==='Escape'){engine?.play('menu_cancel_close',.3);beginJoy();}else return;e.preventDefault();e.stopImmediatePropagation();return;}
  if(stage==='viewDiary'){
   if(e.isComposing||e.target.closest?.('input,textarea,[contenteditable="true"]'))return;
   if(e.target!==canvas&&e.key!=='Escape')return;
   if(deleteDayId){if(e.key==='Escape'){deleteDayId=null;diaryHelp();}else if(e.key==='Enter'&&!e.repeat&&!e.ctrlKey&&!e.altKey&&!e.metaKey)deleteViewedDay();}
   else if(e.key==='Delete'&&!e.repeat&&!e.ctrlKey&&!e.altKey&&!e.metaKey)requestDeleteDay();
   else if(e.key==='ArrowLeft'){viewIndex=Math.max(0,viewIndex-1);diaryScroll=0;diaryHelp();}
   else if(e.key==='ArrowRight'){viewIndex=Math.max(0,Math.min(book.entries.length-1,viewIndex+1));diaryScroll=0;diaryHelp();}
   else if(e.key==='ArrowUp')diaryScroll=Math.max(0,diaryScroll-1);
   else if(e.key==='ArrowDown')diaryScroll++;
   else if(e.key==='Escape'||e.key==='Enter')closeDiary();else return;
   e.preventDefault();e.stopImmediatePropagation();return;
  }
  if(scene==='spring'||stage==='spring'){if(e.key==='Enter'){openDiary();e.preventDefault();e.stopImmediatePropagation();}return;}
  if(e.key.startsWith('Arrow')||e.key==='Enter'){interrupt();}
 },true);
 start.onclick=()=>phase==='title'?playTitle():logJoy();
 window.FarmDay={status:()=>({ready:FarmActors.status().ready,stage,scene,bgmVolume,joyIndex,joys:[...joys],done:[...draft().done],entries:book.entries.filter(e=>!e.temporary).map(e=>({id:e.id,date:e.date,joys:[...e.joys]})),savedEntry:savedEntry?.id||null,diaryView:{entryId:stage==='viewDiary'&&!reviewRecord?book.entries[viewIndex]?.id||null:null,confirmingDelete:deleteDayId},tick,horsePresent:animals.some(a=>a.id==='horse'),pickupFrame:care?.kind==='hen'?care.frame:null,waterPose:stage==='watering'?hooks.petePose?.key:null,springTime:FarmSpring.status().time,springPaused:!FarmSpring.status().started,springScene:FarmSpring.status(),springSounds,saveError,storageKey:JOURNAL}),saveDay,readDiary:openDiary,newEntry,exportDiary};
 async function boot(){while(!IM.glossy_heart||!IM.day_diary_ui)await new Promise(resolve=>requestAnimationFrame(resolve));makeIcons();while(!FarmActors.status().ready)await new Promise(resolve=>requestAnimationFrame(resolve));refreshStart();updateControls();if(phase!=='title')setHelp('Your farm is ready.');}
 boot();
})();

/* Automatic console boot; one native Start prompt opens the farm directly. */
(()=>{
 'use strict';
 const nativePlayTitle=playTitle,dayPhase=phaseTo,dayRefresh=refreshStart,display=document.querySelector('.display'),profile=DATA.titleControls;
 let mode='boot',bootStarted=false,bootCompleted=false,titleLaunched=false,audioPending=false,openingFrameReady=false,openingFrameTime=null,transitionEpoch=0;
 // The base media loader prepares a title poster before starting playback.
 // Keep it and the fallback title canvas off screen throughout console boot.
 video.style.visibility='hidden';video.style.transition='none';video.style.opacity='1';canvas.style.visibility='hidden';
 const boot=document.createElement('video');boot.id='console-boot';boot.playsInline=true;boot.preload='auto';boot.autoplay=true;boot.setAttribute('aria-label','Original PlayStation boot sequence');boot.style.cssText='position:absolute;inset:0;width:100%;height:100%;opacity:1;transition:none;z-index:3;pointer-events:none;object-fit:contain;background:#000';
 boot.src=URL.createObjectURL(new Blob([decode64(DATA.bootVideo.split(',')[1])],{type:'video/mp4'}));display.append(boot);
 const overlay=document.createElement('canvas');overlay.id='title-controls';overlay.width=320;overlay.height=240;overlay.tabIndex=0;overlay.setAttribute('aria-label','Original PlayStation boot sequence');overlay.style.cssText='position:absolute;inset:0;width:100%;height:100%;z-index:4;image-rendering:pixelated';display.append(overlay);const ctx=overlay.getContext('2d');ctx.imageSmoothingEnabled=false;
 function sync(){
  if(mode==='farm'){start.hidden=false;return;}
  start.hidden=true;start.disabled=mode!=='prompt';start.textContent='Press Start';overlay.setAttribute('role',mode==='prompt'?'button':'img');overlay.setAttribute('aria-disabled',String(mode!=='prompt'));
  document.querySelector('#title').disabled=mode==='boot'||mode==='waiting'||mode==='intro';
  for(const b of document.querySelectorAll('nav button'))if(['Diary','Export diary'].includes(b.textContent))b.hidden=true;
  overlay.hidden=false;boot.muted=muted||!bootSoundUnlocked;
  overlay.style.background=mode==='waiting'?'#000':'transparent';
 }
 let bootSoundUnlocked=false;
 function resumeTitleSound(){
  if(!audioPending||mode==='farm'||!titlePlayback||engine?.ctx?.state!=='running')return;
  audioPending=false;stopTitleMusic();engine.title(titleBytes).then(buffer=>{if(mode==='farm')return;titleMusic=engine.ctx.createBufferSource();titleMusic.buffer=buffer;titleMusic.loop=true;titleMusic.loopStart=titleProfile.loopStart;titleMusic.loopEnd=titleProfile.loopEnd;titleMusic.connect(engine.gain);titleMusic.start(0,video.currentTime);});
 }
 function unlock(){
  bootSoundUnlocked=true;boot.muted=muted;sound();engine?.ctx?.resume().then(resumeTitleSound).catch(()=>{});
 }
 document.addEventListener('pointerdown',unlock,{capture:true});document.addEventListener('keydown',unlock,{capture:true});
 function openingFrame(offset){
  return new Promise(resolve=>{
   if(video.requestVideoFrameCallback){const presented=(now,frame)=>{if(frame.mediaTime>=offset-.04&&frame.mediaTime<offset+3)resolve(frame.mediaTime);else{video.currentTime=offset;stopTitleMusic();audioPending=true;video.requestVideoFrameCallback(presented);}};video.requestVideoFrameCallback(presented);}
   else requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(video.currentTime)));
  });
 }
 async function title(){
  const epoch=++transitionEpoch;mode='waiting';openingFrameReady=false;openingFrameTime=null;
  video.style.visibility='hidden';canvas.style.visibility='hidden';ctx.fillStyle='#000';ctx.fillRect(0,0,320,240);sync();
  while(mediaWaiting()){if(epoch!==transitionEpoch)return;await new Promise(requestAnimationFrame);}
  if(epoch!==transitionEpoch)return;
  boot.hidden=true;titleSeen=titleLaunched;const offset=titleSeen?profile.backgroundLoopStart:0;titleLaunched=true;titleProfile={...titleProfile,videoLoopStart:profile.backgroundLoopStart,videoLoopEnd:profile.backgroundLoopEnd};
  // Seek away from the preloaded poster before asynchronous audio decoding.
  video.pause();video.currentTime=offset;await nativePlayTitle();if(epoch!==transitionEpoch)return;
  if(video.seeking)await once(video,'seeked');
  video.style.visibility='visible';const mediaTime=await openingFrame(offset);if(epoch!==transitionEpoch)return;
  openingFrameTime=mediaTime;openingFrameReady=true;mode='intro';ctx.clearRect(0,0,320,240);
  if(engine?.ctx?.state!=='running'){stopTitleMusic();audioPending=true;}sync();resumeTitleSound();setHelp('The original title introduction is playing.');
 }
 async function power(){
  if(bootStarted)return;bootStarted=true;boot.currentTime=0;boot.volume=.5;boot.hidden=false;
  // Browsers may require the first user gesture for audio, never for the boot.
  boot.muted=muted;try{await boot.play();bootSoundUnlocked=true;}catch{boot.muted=true;await boot.play();}sync();
 }
 boot.onended=()=>{bootCompleted=true;title();};
 function activate(){
  if(mode!=='prompt')return;unlock();engine?.play('menu_select',.4);mode='farm';audioPending=false;overlay.hidden=true;boot.hidden=true;boot.pause();
  for(const b of document.querySelectorAll('nav button'))b.hidden=false;document.querySelector('#title').disabled=false;start.hidden=false;
  enterFarm();canvas.focus();
 }
 playTitle=activate;
 phaseTo=function(value){dayPhase(value);if(value==='title'&&mode==='farm'){mode='waiting';overlay.hidden=false;title();}else if(value==='farm'){transitionEpoch++;mode='farm';overlay.hidden=true;boot.pause();boot.hidden=true;start.hidden=false;canvas.style.visibility='visible';video.style.visibility='hidden';}};
 refreshStart=function(){dayRefresh();sync();};start.onclick=()=>phase==='title'?activate():logJoy();video.onclick=activate;overlay.onclick=activate;
 document.addEventListener('keydown',e=>{if(mode==='farm'||e.isComposing)return;if(['Enter',' ','ArrowUp','ArrowDown','Escape'].includes(e.key)){e.preventDefault();e.stopImmediatePropagation();if(e.key==='Enter'||e.key===' ')activate();}},true);
 function paint(now){
  if(mode!=='farm'){
   ctx.clearRect(0,0,320,240);
   if(mode==='waiting'){ctx.fillStyle='#000';ctx.fillRect(0,0,320,240);}
   if(mode==='intro'&&titlePlayback&&video.currentTime>=profile.readyAt){mode='prompt';overlay.setAttribute('aria-label','Press Start to enter the farm');setHelp('Press Start or Enter to enter the farm.');}
   // The recording owns the sole Press Start prompt. This layer stays clear.
   sync();
  }
  requestAnimationFrame(paint);
 }
 window.FarmStartup={status:()=>({mode,bootStarted,bootCompleted,bootTime:boot.currentTime,bootDuration:boot.duration,openingFrameReady,openingFrameTime,interactiveMenu:false,directStart:true,nativePrompt:true,nativePromptSource:'original_title_recording',titleReady:mode==='prompt',audioNeedsGesture:audioPending||(!bootSoundUnlocked&&mode==='boot')}),activate};
 requestAnimationFrame(paint);sync();boot.load();power().catch(e=>setHelp('The console boot could not play: '+e.message));
})();

/* Standalone XP window, matching Casey's existing mGBA chrome. */
(()=>{
 'use strict';
 const root=document.querySelector('main'),box=document.querySelector('.display'),toolbar=document.querySelector('nav'),help=document.querySelector('#help');
 // Reveal the XP chrome only after its real heart has been painted.
 root.style.visibility='hidden';
 const style=document.createElement('style');style.textContent=`
 body{display:block;min-height:100dvh;height:100dvh;overflow:hidden;background:#3a6ea5;font:13px/1.25 Tahoma,"Segoe UI",Arial,sans-serif;color:#000}
 #farmWindow{position:absolute;display:flex;flex-direction:column;box-sizing:border-box;max-width:none;min-width:min(280px,100vw);min-height:min(240px,100dvh);padding:3px;border:1px solid #003eb1;border-radius:8px 8px 0 0;background:#0755d8;box-shadow:2px 4px 12px #0008;user-select:none;isolation:isolate}
 #farmWindow *{box-sizing:border-box}
 #farmWindow button{font:inherit;cursor:default}
 #farmWindow .farm-titlebar{position:relative;display:flex;align-items:center;gap:5px;height:28px;min-height:28px;padding:0 2px 2px;color:#fff;background:linear-gradient(#4395ff 0,#0878f7 12%,#0054e3 65%,#0350d0 85%,#0b63ee);border-radius:5px 5px 0 0;touch-action:none}
 .farm-app-icon{display:block!important;width:20px!important;height:20px!important;flex:none;pointer-events:none;background:transparent;image-rendering:pixelated}
 #farmWindow .farm-title{flex:1;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;font-weight:bold;font-size:13px;text-shadow:1px 1px #00307d;pointer-events:none}
 #farmWindow .farm-window-button{display:grid;place-items:center;flex:none;width:23px;height:22px;margin:0;padding:0;border:1px solid #fff;border-radius:3px;color:#fff;background:linear-gradient(135deg,#99c4ff,#2879f4 45%,#0042be);box-shadow:inset 1px 1px #dbeeff99,inset -1px -1px #003b9b;font:bold 20px/1 Arial,sans-serif;touch-action:manipulation}
 #farmWindow .farm-window-button:hover{filter:brightness(1.15)}
 #farmWindow .farm-window-button:active{filter:brightness(.85)}
 #farmWindow .farm-close{background:linear-gradient(135deg,#f9b5a4,#ed7756 35%,#d43614 65%,#b52b10);box-shadow:inset 1px 1px #fff8,inset -1px -1px #9b240e}
 #farmWindow .farm-min>span{display:block;width:10px;height:3px;align-self:end;margin-bottom:4px;background:white}
 #farmWindow .farm-max>span{display:block;width:12px;height:11px;border:2px solid white;border-top-width:3px}
 #farmWindow .farm-max.farm-restore>span{position:relative;width:10px;height:9px;transform:translate(-1px,1px)}
 #farmWindow .farm-max.farm-restore>span:before{content:"";position:absolute;width:10px;height:9px;border:1px solid white;border-top-width:2px;left:1px;top:-5px}
 #farmWindow .farm-chrome{display:flex;flex-direction:column;flex:1;min-height:0;overflow:hidden;background:#ece9d8;border:1px solid #003b9b}
 #farmWindow .farm-toolbar{display:flex;align-items:center;flex:none;gap:4px;min-height:36px;margin:0;padding:3px 5px;border-bottom:1px solid #aca899;background:linear-gradient(#f7f5e9,#ece9d8);flex-wrap:wrap;color:#000}
 #farmWindow .farm-toolbar button{min-height:25px;padding:3px 7px;border:1px solid #aaa798;border-radius:2px;background:linear-gradient(#fff,#ece9d8);white-space:nowrap;color:#000}
 #farmWindow .farm-toolbar button:hover:not(:disabled){border-color:#316ac5;background:#fff4d0}
 #farmWindow .farm-toolbar button:active:not(:disabled){background:#d8d5c4;box-shadow:inset 1px 1px #999}
 #farmWindow .farm-toolbar button:disabled{color:#9a988f}
 #farmWindow .farm-game-view{display:grid;place-items:center;flex:1;min-width:0;min-height:0;overflow:hidden;background:#000;padding:0}
 #farmWindow .display{max-width:none;flex:none;aspect-ratio:auto;background:#000}
 #farmWindow .display video{object-fit:fill!important}
 #farmWindow .farm-statusbar{display:flex;align-items:center;flex:none;height:23px;padding:2px 17px 2px 3px;background:#ece9d8;border-top:1px solid #fff}
 #farmWindow #help{flex:1;min-width:0;max-width:none;margin:0;padding:1px 4px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;border:1px inset #f5f3e7;min-height:17px;color:#222;font:12px/1.25 Tahoma,"Segoe UI",Arial,sans-serif}
 #farmWindow .farm-resize{position:absolute;right:2px;bottom:2px;width:16px;height:16px;margin:0;padding:0;border:0;border-radius:0;background:repeating-linear-gradient(135deg,transparent 0 3px,#888 3px 4px,#fff 4px 5px);clip-path:polygon(100% 0,100% 100%,0 100%);cursor:nwse-resize;touch-action:none}
 #farmWindow.farm-maximized,#farmWindow:fullscreen{left:0!important;top:0!important;width:100vw!important;height:100dvh!important;border-radius:0;min-width:0;min-height:0}
 #farmWindow.farm-maximized .farm-resize,#farmWindow:fullscreen .farm-resize{display:none}
 #farmWindow textarea{user-select:text}
 #farmWindow :focus-visible{outline:1px dotted #000;outline-offset:2px}
 #farmWindow .farm-window-button:focus-visible{outline-color:#fff;outline-offset:-4px}
 .farm-task{position:fixed;left:10px;bottom:10px;display:flex;align-items:center;gap:6px;min-width:180px;padding:6px 10px;border:1px solid #8db8ff;border-radius:3px;background:linear-gradient(#3985e5,#1958bd);box-shadow:inset 1px 1px #ffffff55;color:#fff;font:13px Tahoma,"Segoe UI",Arial,sans-serif;cursor:default}
 .farm-shortcut{position:fixed;left:24px;top:24px;display:flex;flex-direction:column;align-items:center;gap:6px;width:105px;padding:8px 3px;border:0;background:transparent;color:#fff;font:13px Tahoma,"Segoe UI",Arial,sans-serif;text-shadow:1px 1px #000;cursor:default}
 .farm-shortcut .farm-app-icon{width:40px!important;height:40px!important}
 `;document.head.append(style);
 root.id='farmWindow';root.setAttribute('role','application');root.setAttribute('aria-label','Gratitude Farm');
 const titlebar=document.createElement('div');titlebar.className='farm-titlebar';
 titlebar.innerHTML='<canvas class="farm-app-icon" width="20" height="20" aria-hidden="true"></canvas><span class="farm-title">Gratitude Farm</span><button class="farm-window-button farm-min" aria-label="Minimize Gratitude Farm"><span></span></button><button class="farm-window-button farm-max" aria-label="Maximize Gratitude Farm"><span></span></button><button class="farm-window-button farm-close" aria-label="Close Gratitude Farm">×</button>';
 const chrome=document.createElement('div'),view=document.createElement('div'),status=document.createElement('div'),resize=document.createElement('button');
 chrome.className='farm-chrome';view.className='farm-game-view';status.className='farm-statusbar';resize.className='farm-resize';resize.setAttribute('aria-label','Resize Gratitude Farm');
 toolbar.classList.add('farm-toolbar');toolbar.setAttribute('aria-label','Farm controls');view.append(box);status.append(help);chrome.append(toolbar,view,status);root.replaceChildren(titlebar,chrome,resize);
 const task=document.createElement('button'),shortcut=document.createElement('button');task.className='farm-task';shortcut.className='farm-shortcut';
 for(const el of [task,shortcut]){el.hidden=true;el.innerHTML='<canvas class="farm-app-icon" width="20" height="20" aria-hidden="true"></canvas><span>Gratitude Farm</span>';document.body.append(el);}
 task.setAttribute('aria-label','Restore Gratitude Farm');shortcut.setAttribute('aria-label','Open Gratitude Farm');
 let mode='open',maximized=false,normalRect=null,pausedAt=0,resumeAudio=false,playing=new Set();
 const rect=()=>({left:root.offsetLeft,top:root.offsetTop,width:root.offsetWidth,height:root.offsetHeight});
 function fitWindow(){box.style.width=Math.max(1,view.clientWidth)+'px';box.style.height=Math.max(1,view.clientHeight)+'px';}
 fit=fitWindow;
 function size(r){root.style.left=r.left+'px';root.style.top=r.top+'px';root.style.width=r.width+'px';root.style.height=r.height+'px';fitWindow();}
 size({left:Math.max(0,Math.round((innerWidth-Math.min(790,innerWidth-16))/2)),top:Math.max(0,Math.round((innerHeight-Math.min(685,innerHeight-24))/2)),width:Math.max(1,Math.min(790,innerWidth-16)),height:Math.max(1,Math.min(685,innerHeight-24))});
 new ResizeObserver(fitWindow).observe(view);
 addEventListener('resize',()=>{if(root.hidden)return;if(!maximized){const r=rect();r.width=Math.min(r.width,innerWidth-8);r.height=Math.min(r.height,innerHeight-8);r.left=Math.max(0,Math.min(r.left,innerWidth-r.width));r.top=Math.max(0,Math.min(r.top,innerHeight-r.height));size(r);}fitWindow();});
 function paintIcons(){if(!IM.heartGlyph)return;const glyph=IM.heartGlyph;for(const c of document.querySelectorAll('.farm-app-icon')){const q=c.getContext('2d'),scale=Math.min(16/glyph.width,16/glyph.height),w=glyph.width*scale,h=glyph.height*scale;q.clearRect(0,0,c.width,c.height);q.imageSmoothingEnabled=true;q.imageSmoothingQuality='high';q.drawImage(glyph,Math.round((c.width-w)/2),Math.round((c.height-h)/2),w,h);}root.style.visibility='visible';}
 addEventListener('farm-icons-ready',paintIcons);paintIcons();
 function pauseWindow(){pausedAt=performance.now();playing=new Set([...document.querySelectorAll('video,audio')].filter(v=>!v.paused&&!v.ended));for(const v of playing)v.pause();resumeAudio=engine?.ctx?.state==='running';if(resumeAudio)engine.ctx.suspend().catch(()=>{});keys.clear();}
 function show(){const elapsed=pausedAt?performance.now()-pausedAt:0;if(care?.at)care.at+=elapsed;if(reaction?.at)reaction.at+=elapsed;titleAt+=elapsed;last=performance.now();pausedAt=0;mode='open';root.hidden=false;task.hidden=true;shortcut.hidden=true;if(resumeAudio)engine?.ctx?.resume().catch(()=>{});for(const v of playing)v.play().catch(()=>{});playing.clear();fitWindow();if(FarmDay.status().stage==='joy')input.focus();else canvas.focus();}
 function hide(next){if(mode!=='open')return;pauseWindow();mode=next;root.hidden=true;task.hidden=next!=='minimized';shortcut.hidden=next!=='closed';(next==='minimized'?task:shortcut).focus();}
 // Keep the existing animation clock and source media paused while the window
 // is hidden. Restoring resumes the same day rather than advancing unseen.
 const farmRender=render;render=function(now){if(root.hidden){last=now;requestAnimationFrame(render);return;}farmRender(now);};
 document.addEventListener('play',e=>{if(root.hidden&&e.target instanceof HTMLMediaElement){playing.add(e.target);e.target.pause();}},true);
 const maxButton=titlebar.querySelector('.farm-max');
 function toggleMax(){if(!maximized)normalRect=rect();maximized=!maximized;root.classList.toggle('farm-maximized',maximized);maxButton.classList.toggle('farm-restore',maximized);maxButton.setAttribute('aria-label',(maximized?'Restore':'Maximize')+' Gratitude Farm');if(!maximized&&normalRect)size(normalRect);fitWindow();}
 function action(button,fn){button.addEventListener('click',e=>{e.preventDefault();e.stopPropagation();fn();});button.addEventListener('keydown',e=>{if(['Enter',' '].includes(e.key))e.stopPropagation();});}
 action(titlebar.querySelector('.farm-min'),()=>hide('minimized'));action(titlebar.querySelector('.farm-close'),()=>hide('closed'));action(maxButton,toggleMax);action(task,show);action(shortcut,show);
 titlebar.addEventListener('dblclick',e=>{if(!e.target.closest('button'))toggleMax();});
 function grip(el,resizing){el.addEventListener('pointerdown',e=>{if(e.button!==0||maximized||e.target.closest('.farm-window-button'))return;e.preventDefault();const start=rect(),x=e.clientX,y=e.clientY;el.setPointerCapture(e.pointerId);const move=event=>{const dx=event.clientX-x,dy=event.clientY-y;if(resizing)size({...start,width:Math.max(Math.min(280,innerWidth),Math.min(innerWidth-start.left,start.width+dx)),height:Math.max(Math.min(240,innerHeight),Math.min(innerHeight-start.top,start.height+dy))});else{root.style.left=Math.max(120-start.width,Math.min(innerWidth-120,start.left+dx))+'px';root.style.top=Math.max(0,Math.min(innerHeight-28,start.top+dy))+'px';}};const end=()=>{el.removeEventListener('pointermove',move);el.removeEventListener('pointerup',end);el.removeEventListener('pointercancel',end);};el.addEventListener('pointermove',move);el.addEventListener('pointerup',end);el.addEventListener('pointercancel',end);});}
 grip(titlebar,false);grip(resize,true);
 // Window buttons must receive keyboard activation before the game's global
 // Enter/arrow handlers, including while a diary menu or spring is open.
 addEventListener('keydown',e=>{
  const button=e.target.closest?.('.farm-titlebar button,.farm-toolbar button,.farm-task,.farm-shortcut');
  if(button&&['Enter',' '].includes(e.key)){e.preventDefault();e.stopImmediatePropagation();button.click();return;}
  if(parent!==window)return;if(e.target!==resize||!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)||maximized)return;
  e.preventDefault();e.stopImmediatePropagation();const r=rect();if(e.key==='ArrowLeft')r.width-=16;if(e.key==='ArrowRight')r.width+=16;if(e.key==='ArrowUp')r.height-=16;if(e.key==='ArrowDown')r.height+=16;r.width=Math.max(280,Math.min(innerWidth-r.left,r.width));r.height=Math.max(240,Math.min(innerHeight-r.top,r.height));size(r);
 },true);
 document.querySelector('#full').onclick=()=>{if(document.fullscreenElement)document.exitFullscreen();else root.requestFullscreen?.().catch(()=>{});};
 document.addEventListener('fullscreenchange',fitWindow);
 window.FarmWindow={status:()=>({mode,maximized,bounds:rect()}),show,minimize:()=>hide('minimized'),close:()=>hide('closed')};
})();

/* The child owns its existing XP chrome; Casey owns desktop placement/task state. */
if(parent!==window){
 const send=(action,detail={})=>parent.postMessage({type:'casey-gratitude-farm',action,...detail},location.origin),root=document.querySelector('#farmWindow');
 const style=document.createElement('style');style.textContent='html,body{margin:0;width:100%;height:100%;background:transparent!important;overflow:hidden}#farmWindow{position:fixed!important;left:0!important;top:0!important;width:100%!important;height:100%!important;max-width:none!important;min-width:0!important;min-height:0!important}.farm-task,.farm-shortcut{display:none!important}';document.head.append(style);
 const button=(cls,action)=>root.querySelector(cls).addEventListener('click',e=>{e.preventDefault();e.stopImmediatePropagation();if(action==='minimize')FarmWindow.minimize();else FarmWindow.close();send(action);},true);
 button('.farm-min','minimize');button('.farm-close','close');
 root.querySelector('.farm-max').addEventListener('click',()=>send('maximize'),true);
 const title=root.querySelector('.farm-titlebar');title.addEventListener('dblclick',e=>{if(!e.target.closest('button'))send('maximize');},true);
 function desktopDrag(node,mode){node.addEventListener('pointerdown',e=>{if(e.button!==0||e.target.closest('button')&&mode==='move')return;e.preventDefault();e.stopImmediatePropagation();node.setPointerCapture(e.pointerId);send('dragStart',{mode,x:e.screenX,y:e.screenY});const move=p=>send('dragMove',{x:p.screenX,y:p.screenY});const end=()=>{node.removeEventListener('pointermove',move,true);node.removeEventListener('pointerup',end,true);node.removeEventListener('pointercancel',end,true);send('dragEnd');};node.addEventListener('pointermove',move,true);node.addEventListener('pointerup',end,true);node.addEventListener('pointercancel',end,true);},true);}
 desktopDrag(title,'move');desktopDrag(root.querySelector('.farm-resize'),'resize');
 addEventListener('keydown',e=>{if(e.target!==root.querySelector('.farm-resize')||!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key))return;e.preventDefault();e.stopImmediatePropagation();send('resizeBy',{dx:e.key==='ArrowLeft'?-16:e.key==='ArrowRight'?16:0,dy:e.key==='ArrowUp'?-16:e.key==='ArrowDown'?16:0});},true);
 addEventListener('message',e=>{if(e.source!==parent||e.origin!==location.origin||e.data?.type!=='casey-gratitude-farm-host')return;if(e.data.action==='show')FarmWindow.show();if(e.data.action==='minimize')FarmWindow.minimize();if(e.data.action==='close')FarmWindow.close();});
 addEventListener('pointerdown',()=>send('front'),true);
 window.GratitudeFarmEmbedding={status:()=>({audioState:engine?.ctx?.state||null,masterGain:engine?.gain?.gain.value??null,window:FarmWindow.status()})};
 send('ready');
}
document.body.style.visibility='visible';

})().catch(e=>{document.body.style.visibility='visible';document.querySelector('#help').textContent='Gratitude Farm could not load its local files. Run Add Gratitude Farm to Casey.cmd.';parent.postMessage({type:'casey-gratitude-farm',action:'error'},location.origin);console.error(e);});
