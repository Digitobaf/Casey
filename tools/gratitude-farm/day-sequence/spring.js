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
