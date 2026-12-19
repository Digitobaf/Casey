/* Isolated visual layer. The approved walking renderer and movement stay intact. */
(()=>{
 'use strict';
 const cfg=DATA.animalMotion,approvedDrawFarm=drawFarm,approvedDrawFarmer=drawFarmer,basePhase=phaseTo,baseIdleDown=DATA.idleDown,baseIdleUp=DATA.idleUp;
 const layer=document.createElement('canvas');layer.width=W;layer.height=H;const ground=layer.getContext('2d');ground.imageSmoothingEnabled=false;
 const originalBackground=()=>IM.farm,states=[],log=[];let installed=false,paused=false,clock=0,previous=0,lastPeteMove=0,selectedPetePose=null,seed=37191;
 const random=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return(seed>>>0)/4294967296;};
 // Preview edits stay in memory. The original farm's storage is read but never written.
 remember=()=>{};
 phaseTo=()=>basePhase('farm');
 prepareBrush=()=>Promise.resolve();
 function resizePoses(){for(const [key,p]of Object.entries(cfg.poses)){const source=IM[key],c=document.createElement('canvas');c.width=p.size[0];c.height=p.size[1];const ctx=c.getContext('2d');ctx.imageSmoothingEnabled=true;ctx.drawImage(source,0,0,c.width,c.height);IM[key]=c;}}
 function dogMask(surface){
  const c=surface.getContext('2d'),im=c.getImageData(0,0,surface.width,surface.height),p=im.data,w=surface.width,h=surface.height,valid=new Uint8Array(w*h),seen=new Uint8Array(w*h);let largest=[];
  for(let i=0;i<w*h;i++){const r=p[i*4],green=p[i*4+1],b=p[i*4+2];valid[i]=b>r*.78&&green>r*.9?0:1;}
  for(let start=0;start<w*h;start++){
   if(!valid[start]||seen[start])continue;const group=[],stack=[start];seen[start]=1;
   while(stack.length){const i=stack.pop(),x=i%w,y=Math.floor(i/w);group.push(i);for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const xx=x+dx,yy=y+dy,j=yy*w+xx;if(xx<0||xx>=w||yy<0||yy>=h||seen[j]||!valid[j])continue;seen[j]=1;stack.push(j);}}
   if(group.length>largest.length)largest=group;
  }
  if(largest.length<150)throw Error('Dog outline not found in the original recording.');
  const mask=new Uint8Array(w*h);largest.forEach(i=>mask[i]=1);const outside=new Uint8Array(w*h),stack=[];
  for(let x=0;x<w;x++)stack.push(x,(h-1)*w+x);for(let y=0;y<h;y++)stack.push(y*w,y*w+w-1);
  while(stack.length){const i=stack.pop();if(outside[i]||mask[i])continue;outside[i]=1;const x=i%w,y=Math.floor(i/w);for(const [dx,dy]of [[1,0],[-1,0],[0,1],[0,-1]]){const xx=x+dx,yy=y+dy;if(xx>=0&&xx<w&&yy>=0&&yy<h&&!outside[yy*w+xx]&&!mask[yy*w+xx])stack.push(yy*w+xx);}}
  let left=w,top=h,right=0,bottom=0,totalX=0,total=0;
  for(let i=0;i<w*h;i++){const keep=mask[i]||!outside[i];p[i*4+3]=keep?255:0;if(keep){const x=i%w,y=Math.floor(i/w);left=Math.min(left,x);top=Math.min(top,y);right=Math.max(right,x);bottom=Math.max(bottom,y);totalX+=x;total++;}}
  c.putImageData(im,0,0);const crop=document.createElement('canvas');crop.width=right-left+1;crop.height=bottom-top+1;crop.getContext('2d').drawImage(surface,left,top,crop.width,crop.height,0,0,crop.width,crop.height);
  return {image:crop,anchor:[Math.round(totalX/total-left),crop.height-1]};
 }
 let dogLoading;
 extractDog=async()=>{
  if(dogLoading)return dogLoading;
  dogLoading=(async()=>{
   const bytes=decode64(DATA.gameplayVideo.split(',')[1]),url=URL.createObjectURL(new Blob([bytes],{type:'video/mp4'})),reader=document.createElement('video');reader.muted=true;reader.src=url;const frames=[];
   try{const loaded=once(reader,'loadeddata');reader.load();await loaded;for(let i=0;i<cfg.dogCapture.times.length;i++){
    const seeked=once(reader,'seeked');reader.currentTime=cfg.dogCapture.times[i];await seeked;const [x,y,w,h]=cfg.dogCapture.crop,c=document.createElement('canvas');c.width=w;c.height=h;c.getContext('2d').drawImage(reader,x*2,y*2,w*2,h*2,0,0,w,h);const cut=dogMask(c),key='am_dog_'+i;IM[key]=cut.image;cfg.poses[key]={size:[cut.image.width,cut.image.height],anchor:cut.anchor};frames.push(key);
   }}finally{reader.pause();reader.removeAttribute('src');reader.load();URL.revokeObjectURL(url);}
   cfg.species.dog={front:{stand:frames[0],idle:frames,walk:frames},back:{stand:frames[0],idle:frames,walk:frames}};IM.dog=IM[frames[0]];
   if(!animals.some(a=>a.id==='dog'))animals.push({id:'dog',key:'dog',x:137,y:139,anchor:cfg.poses[frames[0]].anchor,radius:10,approach:[159,145]});
   log.push('dog_frames_from_owner_recording');return frames;
  })();return dogLoading;
 };
 function shadow(ctx,x,y,rx,ry){
  ctx.fillStyle='rgba(40,43,20,.10)';ctx.beginPath();ctx.ellipse(Math.round(x)+1,Math.round(y)+1,rx+3,ry+1.5,0,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='rgba(36,39,17,.16)';ctx.beginPath();ctx.ellipse(Math.round(x),Math.round(y),rx,ry,0,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='rgba(28,31,14,.23)';ctx.beginPath();ctx.ellipse(Math.round(x),Math.round(y),rx*.6,Math.max(1,ry*.5),0,0,Math.PI*2);ctx.fill();
 }
 function addState(a,index){
  const type=a.id.startsWith('hen')?'chicken':a.id;
  if(type==='horse'){a.x=205;a.y=121;}if(type==='dog'){a.x=137;a.y=139;}
  const offsets={cow:4.3,sheep:3.2,hen:1.1,hen2:3.6,horse:5,dog:2};
  const s={animal:a,type,home:[a.x,a.y],view:type==='cow'?'back':'front',flip:false,travel:null,distance:0,nextMove:offsets[a.id],idleOffset:index*.83,pose:null,changes:0,moved:0};
  if(type==='chicken')s.view='back';states.push(s);pose(s,cfg.species[type][s.view].stand);approach(s);
 }
 function pose(s,key){if(s.pose!==key){s.changes++;s.pose=key;}const a=s.animal;a.key=key;a.anchor=cfg.poses[key].anchor;a.flip=s.flip;}
 function npcAllowed(s,x,y){
  if(s.type==='dog'){if(x<124||x>150||y<132||y>147)return false;}else if(!pointInside(x,y))return false;
  const a=s.animal;
  if(Math.hypot((x-farmer.x)/(a.radius+11),(y-farmer.y)/(a.radius*.5+8))<1)return false;
  return !animals.some(b=>b!==a&&Math.hypot((x-b.x)/(a.radius+b.radius+2),(y-b.y)/((a.radius+b.radius)*.5+3))<1);
 }
 function beginStep(s){
  const a=s.animal,limit=s.type==='horse'?15:s.type==='cow'?13:s.type==='dog'?8:11;
  for(let attempt=0;attempt<12;attempt++){
   let [dx,dy]=[[2,1],[-2,-1],[-2,1],[2,-1]][Math.floor(random()*4)];if(s.type==='dog')dy=0;
   const amount=5+random()*6,length=Math.hypot(dx,dy),x=a.x+dx/length*amount,y=a.y+dy/length*amount;
   if(Math.hypot(x-s.home[0],y-s.home[1])>limit||!npcAllowed(s,x,y)||!npcAllowed(s,(x+a.x)/2,(y+a.y)/2))continue;
   s.travel={x,y};s.view=dy<0?'back':'front';s.flip=dx>0;s.distance=0;s.nextMove=clock+5+random()*5;return;
  }
  s.nextMove=clock+1.5;
 }
 function approach(s){
  const a=s.animal;
  for(const padding of [5,11,18])for(const [dx,dy]of [[-1,1],[1,1],[-1,-1],[1,-1]]){
   const x=a.x+dx*(a.radius+padding),y=a.y+dy*5;if(allowed(x,y)){a.approach=[x,y];return;}
  }
 }
 function update(now){
  const dt=previous?Math.min(.05,(now-previous)/1000):0;previous=now;if(!paused)clock+=dt;
  if(farmer.moving||care)lastPeteMove=clock;
  const occupied=farmer.moving||route.length||pendingAnimal||care;
  for(const s of states){
   const a=s.animal;
   if(!paused&&!occupied&&clock>=s.nextMove&&!s.travel)beginStep(s);
   let walking=false;
   if(s.travel&&!paused&&!occupied){
    const dx=s.travel.x-a.x,dy=s.travel.y-a.y,distance=Math.hypot(dx,dy),amount=Math.min(distance,dt*(s.type==='chicken'?9:8));
    if(distance<.05){s.travel=null;s.nextMove=clock+4+random()*5;}
    else{const x=a.x+dx/distance*amount,y=a.y+dy/distance*amount;if(npcAllowed(s,x,y)){a.x=x;a.y=y;s.distance+=amount;s.moved+=amount;walking=true;}else{s.travel=null;s.nextMove=clock+2;}}
   }
   const family=cfg.species[s.type][s.view];
   if(walking)pose(s,family.walk[Math.floor(s.distance/1.5)%family.walk.length]);
   else{
    const t=(clock+s.idleOffset)%4.8,active=t<1.3&&!care;
    pose(s,active?family.idle[Math.min(family.idle.length-1,Math.floor(t/1.3*family.idle.length))]:family.stand);
   }
   approach(s);
  }
  selectedPetePose=null;const rest=clock-lastPeteMove;
  if(!farmer.moving&&!care&&rest>5){const t=(rest-5)%13;if(t<.85)selectedPetePose=cfg.peteEmote[t<.22||t>.62?0:1];}
 }
 drawFarmer=function(){
  if(!installed||farmer.moving||care){approvedDrawFarmer();return;}
  if(selectedPetePose){DATA.idleDown=selectedPetePose;DATA.idleUp=selectedPetePose;}
  try{approvedDrawFarmer();}finally{DATA.idleDown=baseIdleDown;DATA.idleUp=baseIdleUp;}
 };
 drawFarm=function(now){
  if(!installed){approvedDrawFarm(now);return;}
  update(now);const background=originalBackground();ground.drawImage(background,0,0,W,H);
  for(const s of states){const radius={cow:[14,4],sheep:[10,3],chicken:[6,2],horse:[13,4],dog:[9,3]}[s.type];shadow(ground,s.animal.x,s.animal.y,...radius);}
  const standing=selectedPetePose||(['NW','NE'].includes(farmer.facing)?baseIdleUp:baseIdleDown);let feet=farmer.y-1;
  if(!farmer.moving&&!care){const im=IM[standing.key],size=standing.draw_size||[im.width,im.height];feet=farmer.y+size[1]-1-standing.anchor_feet[1];}
  shadow(ground,farmer.x,feet,9,3);IM.farm=layer;
  try{approvedDrawFarm(now);}finally{IM.farm=background;}
 };
 // Original actor renderer needs the chosen NPC's horizontal facing too.
 const baseActor=actor;
 actor=function(key,anchor,x,y,flip=false){const s=states.find(s=>s.pose===key&&s.animal.x===x&&s.animal.y===y);baseActor(key,anchor,x,y,s?s.flip:flip);};
 function reset(){clock=0;lastPeteMove=0;previous=0;keys.clear();route=[];care=null;pendingAnimal=null;reaction=null;farmer.x=187;farmer.y=164;farmer.distance=0;farmer.moving=false;for(const s of states){[s.animal.x,s.animal.y]=s.home;s.travel=null;s.nextMove=1+random()*5;approach(s);}}
 document.querySelector('h1').textContent='GRATITUDE FARM / Animals in motion';
 document.title='Gratitude Farm — Animal Motion Mockup';
 for(const node of document.querySelectorAll('#start,#title,#sound,.file'))node.hidden=true;
 const nav=document.querySelector('nav'),pause=document.createElement('button'),resetButton=document.createElement('button');pause.textContent='Pause animals';pause.setAttribute('aria-pressed','false');pause.disabled=true;pause.onclick=()=>{paused=!paused;pause.textContent=paused?'Resume animals':'Pause animals';pause.setAttribute('aria-pressed',String(paused));previous=0;};resetButton.textContent='Reset scene';resetButton.disabled=true;resetButton.onclick=reset;nav.prepend(pause,resetButton);
 window.FarmAnimalMockup={status:()=>({ready:installed,paused,clock,peteEmote:selectedPetePose?.key||null,animals:states.map(s=>({id:s.animal.id,x:s.animal.x,y:s.animal.y,pose:s.pose,anchor:s.animal.anchor,view:s.view,flip:s.flip,changes:s.changes,moved:s.moved,walking:!!s.travel})),events:[...log]}),pause:()=>pause.click(),reset};
 async function boot(){
  while(!ready)await new Promise(resolve=>requestAnimationFrame(resolve));resizePoses();
  try{await extractDog();}catch(e){setHelp('Dog motion could not be decoded: '+e.message);log.push('dog_motion_unavailable');}
  animals.forEach(addState);installed=true;phaseTo('farm');canvas.focus();pause.disabled=resetButton.disabled=false;document.querySelector('#asset-status').textContent='Separate, silent animal-motion mockup. Your approved farm is kept as it is.';setHelp('Watch the animals, or click open ground and use the arrow keys to walk Pete.');log.push('native_animals_and_ground_shadows_ready');
 }
 boot();
})();
