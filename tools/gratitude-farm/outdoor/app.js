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
function decode64(s){const raw=atob(s),out=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)out[i]=raw.charCodeAt(i);return out;}
function remember(){try{localStorage.setItem(STORE,JSON.stringify({joys,muted}));}catch{}}
function plain(s){return String(s).replace(/[‘’]/g,"'").replace(/[“”]/g,'"').replace(/[–—]/g,'-');}
function text(s,x,y){for(const ch of plain(s)){const cell=(DATA.charmap[ch]||DATA.charmap['?']).cell;if(ch!==' ')g.drawImage(FONT,...cell,Math.round(x),Math.round(y),8,12);x+=8;}}
function wrap(s,width=44){const out=[];let line='';for(const word of plain(s).split(/\s+/)){if((line.length?line.length+1:0)+word.length>width){out.push(line);line='';}for(const c of (line?' ':'')+word){line+=c;if(line.length===width){out.push(line);line='';}}}if(line||!out.length)out.push(line);return out;}
function font(){const c=document.createElement('canvas');c.width=c.height=256;const ctx=c.getContext('2d'),px=ctx.createImageData(256,256),indices=atob(DATA.fontIndices);for(let i=0;i<indices.length;i++){const n=indices.charCodeAt(i),p=DATA.fontPalette[n],o=i*4;px.data[o]=p[0];px.data[o+1]=p[1];px.data[o+2]=p[2];px.data[o+3]=n===1||n===2?0:255;}ctx.putImageData(px,0,0);return c;}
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
