/* Automaton: independent Casey program; approved Aladdin tent preview. */
/* Original Aladdin video frames; random silent automaton idles and a spinning token. */
(()=>{
'use strict';
const MEDIA={"width":1254,"height":1254,"scene":{"x":384,"y":430,"width":486,"height":735,"sourceX":104,"sourceY":127,"sourceWidth":162,"sourceHeight":245},"head":{"x":104,"y":127,"width":162,"height":155,"columns":4,"count":12},"coin":{"width":100,"height":100,"columns":6,"count":24},"sourceVideoSha256":"ddff8a406f330ac3aa45edb1d6e3ac14bf202c1aa0121b5fd209023d43062ea2","poseSeconds":[38,39.1,39.4,28,27.8,30,35,36.2,37.1,29.2,29.6,38.6],"coinSeconds":[47,48],"poster":"/assets/images/6388d85c8317b29ebc41dd8b.png","head_atlas":"/assets/images/1bbf5717e6ccf6cc4ea74713.png","coin_atlas":"/assets/images/1689902430add245cc369787.png","tent":"/assets/images/a391d19fe91253ca172fe930.png","icon":"/assets/images/091c5acc048aaf0994372c5e.png","coin_sound":"/assets/audio/9dcad5b56c5b692efbe69a3a.mp3","ball":"/assets/images/13a5db74ed87d109b59b8388.png","ball_box":{"x":495,"y":895,"size":258},"ball_source":{"x":65,"y":65,"width":1114,"height":1131},"ball_slot":{"x":0.509,"y":0.2},"ball_base":"/assets/images/5eec85fbc8e57804d65802a7.png","base_box":{"x":528,"y":1120,"width":192,"height":72},"base_source":{"x":383,"y":117,"width":1405,"height":527}};
window.CaseyAutomatonBooth={install(h){
 const {root,art,globe,answer,hit,screen,reduced}=h;if(root.dataset.fortuneBooth)return;
 root.dataset.fortuneBooth='1';root.dataset.coinState='idle';root.dataset.headFrame='0';root.dataset.coinFrame='0';
 root.setAttribute('aria-label','Automaton');h.icon.title='Automaton — double-click to open';h.icon.querySelector('span').textContent='Automaton';
 h.task.lastChild.textContent='Automaton';h.icon.querySelector('img').src=MEDIA.icon;h.task.querySelector('img').src=MEDIA.icon;h.media.art=MEDIA.poster;
 hit.setAttribute('aria-label','Ask the Automaton');h.stand.title='Drag the tent to move the Automaton';
 for(const b of root.querySelectorAll('.automaton-control'))for(const name of ['title','aria-label'])if(b.hasAttribute(name))b.setAttribute(name,b.getAttribute(name).replace('Automaton','Automaton'));
 const canvas=document.createElement('canvas');canvas.className='automaton-booth-art';canvas.setAttribute('aria-hidden','true');root.prepend(canvas);
 const falling=document.createElement('canvas');falling.className='automaton-falling-coin';falling.setAttribute('aria-hidden','true');root.append(falling);
 const slot=document.createElement('span');slot.className='automaton-coin-slot';slot.setAttribute('aria-hidden','true');root.append(slot);
 const coin=document.createElement('button');coin.type='button';coin.className='automaton-coin';coin.setAttribute('aria-label','Drop a coin into the crystal ball');coin.title='Drag the coin to the slot in the ball, or click to drop it.';
 const token=document.createElement('canvas');token.width=token.height=100;token.setAttribute('aria-hidden','true');coin.append(token);root.append(coin);
 const menu=document.createElement('div');menu.className='automaton-context-menu';menu.hidden=true;menu.setAttribute('role','menu');menu.setAttribute('aria-label','Automaton window');root.append(menu);
 const hideMenu=()=>{menu.hidden=true;};
 for(const [label,selector]of [['Minimize','[aria-label^="Minimize"]'],['Close','[aria-label^="Close"]']]){
  const item=document.createElement('button');item.type='button';item.textContent=label;item.setAttribute('role','menuitem');item.addEventListener('click',e=>{e.stopPropagation();hideMenu();root.querySelector('.automaton-controls '+selector)?.click();});menu.append(item);
 }
 root.addEventListener('contextmenu',e=>{e.preventDefault();e.stopPropagation();h.front();const r=root.getBoundingClientRect();menu.hidden=false;const x=(e.clientX-r.left)*root.clientWidth/r.width,y=(e.clientY-r.top)*root.clientHeight/r.height;menu.style.left=Math.max(0,Math.min(root.clientWidth-menu.offsetWidth-2,x))+'px';menu.style.top=Math.max(0,Math.min(root.clientHeight-menu.offsetHeight-2,y))+'px';menu.firstElementChild.focus({preventScroll:true});});
 document.addEventListener('pointerdown',e=>{if(!menu.contains(e.target))hideMenu();});
 menu.addEventListener('keydown',e=>{e.stopPropagation();const items=[...menu.querySelectorAll('button')],at=items.indexOf(document.activeElement);if(e.key==='Escape'){e.preventDefault();hideMenu();hit.focus({preventScroll:true});}if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();items[(at+(e.key==='ArrowDown'?1:-1)+items.length)%items.length].focus();}});
 const tokenCtx=token.getContext('2d'),ctx=canvas.getContext('2d'),fallCtx=falling.getContext('2d');
 let head=null,coins=null,tent=null,tentRaster=null,ball=null,base=null,clothBacking=null,loading=false,timer=0,depositFrame=0,drag=null,depositing=false,coinX=0,coinY=0,coinIndex=0,headIndex=0,headAngle=0,headDue=0,coinDue=0,sequence=[],step=0,sway=0,ignoreClickUntil=0;
 const W=MEDIA.width,H=MEDIA.height,headSpec=MEDIA.head;
 const glassBox=MEDIA.ball_box;
 for(const node of [globe,hit]){node.style.left=(glassBox.x/W*100)+'%';node.style.top=(glassBox.y/H*100)+'%';node.style.width=(glassBox.size/W*100)+'%';}
 slot.style.left=((glassBox.x+glassBox.size*(MEDIA.ball_slot.x-.08))/W*100)+'%';slot.style.top=((glassBox.y+glassBox.size*MEDIA.ball_slot.y)/H*100)+'%';slot.style.width=(glassBox.size*.16/W*100)+'%';slot.style.height=(glassBox.size*.008/H*100)+'%';

 const active=()=>h.isOpened()&&!root.hidden&&!document.hidden;
 const busy=()=>['thinking','writing'].includes(h.getPhase());
 const home=()=>({x:root.clientWidth*.646,y:root.clientHeight*.619});
 const slotPoint=()=>({x:root.clientWidth*(glassBox.x+glassBox.size*MEDIA.ball_slot.x)/W,y:root.clientHeight*(glassBox.y+glassBox.size*MEDIA.ball_slot.y)/H});
 const coinSize=()=>Math.max(24,root.clientWidth*.062);
 function positionCoin(){coin.style.left=coinX+'px';coin.style.top=coinY+'px';}
 function returnCoin(){const p=home();coinX=p.x;coinY=p.y;positionCoin();root.dataset.coinState='idle';coin.hidden=false;}
 function resize(){
  const w=root.clientWidth,hgt=root.clientHeight,dpr=Math.min(2,devicePixelRatio||1);if(!w||!hgt)return;
  for(const c of [canvas,falling]){const x=Math.round(w*dpr),y=Math.round(hgt*dpr);if(c.width!==x||c.height!==y){c.width=x;c.height=y;}}
  if(!drag&&!depositing)returnCoin();paint();
 }
 h.setLayout(function(){
  if(!h.isOpened())return;const sw=screen.clientWidth,sh=Math.max(1,screen.clientHeight-32),w=Math.max(1,Math.min(520,sw-12,(sh-10)*W/H)),height=w*H/W;
  root.style.width=w+'px';root.style.height=height+'px';root.style.left=Math.round(Math.max(0,sw-w)*h.position.x)+'px';root.style.top=Math.round(Math.max(0,sh-height)*h.position.y)+'px';root.style.setProperty('--automaton-unit',w/520+'px');h.effects.resize();resize();
 });
 function paint(){
  if(!art.complete||!art.naturalWidth)return;
  const sx=canvas.width/W,sy=canvas.height/H,s=MEDIA.scene,scale=s.width/s.sourceWidth;ctx.setTransform(sx,0,0,sy,0,0);ctx.clearRect(0,0,W,H);
  ctx.save();ctx.beginPath();ctx.rect(235,435,795,755);ctx.clip();
  if(clothBacking)ctx.drawImage(clothBacking,235,435,795,755);else{ctx.fillStyle='#302044';ctx.fillRect(235,435,795,755);}ctx.drawImage(art,s.sourceX,s.sourceY,s.sourceWidth,s.sourceHeight,s.x,s.y,s.width,s.height);
  if(head?.complete&&head.naturalWidth){
   const r=headSpec;ctx.save();ctx.beginPath();ctx.rect(s.x,s.y,r.width*scale,r.height*scale);ctx.clip();ctx.translate(s.x+r.width*scale/2,s.y+r.height*scale*.8);ctx.rotate(headAngle*Math.PI/180);
   ctx.drawImage(head,(headIndex%r.columns)*r.width,Math.floor(headIndex/r.columns)*r.height,r.width,r.height,-r.width*scale/2,-r.height*scale*.8,r.width*scale,r.height*scale);ctx.restore();
  }
  ctx.restore();
  if(base?.complete&&base.naturalWidth){const b=MEDIA.base_box,s=MEDIA.base_source;ctx.drawImage(base,s.x,s.y,s.width,s.height,b.x,b.y,b.width,b.height);}
  if(ball?.complete&&ball.naturalWidth){const b=MEDIA.ball_box,source=MEDIA.ball_source;ctx.save();ctx.beginPath();ctx.arc(b.x+b.size/2,b.y+b.size/2,b.size/2,0,Math.PI*2);ctx.clip();ctx.drawImage(ball,source.x,source.y,source.width,source.height,b.x,b.y,b.size,b.size);ctx.restore();}

  if(tentRaster)ctx.drawImage(tentRaster,0,0,W,H);
  // The front half of the actual seat wraps over the bottom of the glass.
  if(base?.complete&&base.naturalWidth){const b=MEDIA.base_box,s=MEDIA.base_source,cx=b.x+b.width/2,cy=b.y+b.height*.12,rx=b.width*.35,ry=b.height*.12;ctx.save();ctx.beginPath();ctx.moveTo(b.x,cy);ctx.lineTo(cx-rx,cy);ctx.ellipse(cx,cy,rx,ry,0,Math.PI,0,true);ctx.lineTo(b.x+b.width,cy);ctx.lineTo(b.x+b.width,b.y+b.height);ctx.lineTo(b.x,b.y+b.height);ctx.closePath();ctx.clip();ctx.drawImage(base,s.x,s.y,s.width,s.height,b.x,b.y,b.width,b.height);ctx.restore();}
  if(coins?.complete&&coins.naturalWidth){const c=MEDIA.coin;tokenCtx.clearRect(0,0,100,100);tokenCtx.drawImage(coins,(coinIndex%c.columns)*c.width,Math.floor(coinIndex/c.columns)*c.height,c.width,c.height,0,0,100,100);}
  root.dataset.headFrame=String(headIndex);root.dataset.coinFrame=String(coinIndex);root.dataset.headAngle=String(headAngle);
 }
 function load(){
  if(loading)return;loading=true;
  head=new Image();coins=new Image();tent=new Image();ball=new Image();base=new Image();base.onload=()=>{root.dataset.baseReady="true";paint();};head.onload=paint;coins.onload=paint;ball.onload=()=>{root.dataset.ballReady="true";paint();};
  tent.onload=()=>{
   // Preserve the supplied RGB artwork and key only its black canvas when drawing.
   tentRaster=document.createElement('canvas');tentRaster.width=tent.naturalWidth;tentRaster.height=tent.naturalHeight;const tc=tentRaster.getContext('2d',{willReadFrequently:true});tc.drawImage(tent,0,0);const data=tc.getImageData(0,0,tentRaster.width,tentRaster.height);
   for(let i=0;i<data.data.length;i+=4){const value=Math.max(data.data[i],data.data[i+1],data.data[i+2]);data.data[i+3]=Math.round(data.data[i+3]*Math.min(255,Math.max(0,(value-3)*17))/255);}tc.putImageData(data,0,0);
   clothBacking=document.createElement('canvas');clothBacking.width=795;clothBacking.height=755;
   const tile=document.createElement('canvas');tile.width=160;tile.height=755;const tx=tile.getContext('2d');tx.drawImage(tent,252,538,40,82,0,0,80,755);tx.save();tx.translate(160,0);tx.scale(-1,1);tx.drawImage(tent,252,538,40,82,0,0,80,755);tx.restore();
   const cc=clothBacking.getContext('2d');cc.fillStyle=cc.createPattern(tile,'repeat');cc.fillRect(0,0,795,755);const shade=cc.createLinearGradient(0,0,0,755);shade.addColorStop(0,'#10051e66');shade.addColorStop(1,'#10051e22');cc.fillStyle=shade;cc.fillRect(0,0,795,755);
   root.dataset.tentReady='true';paint();
  };
  const fail=()=>{h.hint.textContent='The booth artwork could not load. Keep its new images in the assets folder.';};head.onerror=fail;coins.onerror=fail;tent.onerror=fail;ball.onerror=fail;base.onerror=fail;
  head.src=MEDIA.head_atlas;coins.src=MEDIA.coin_atlas;tent.src=MEDIA.tent;ball.src=MEDIA.ball;base.src=MEDIA.ball_base;
 }
 function nextSequence(now){
  const choices=[[0,6,1,2,6,0],[0,10,3,4,10,0],[0,5,8,5,0],[0,9,11,9,0]];
  sequence=choices[Math.floor(Math.random()*choices.length)];step=0;sway=Math.random()<.5?-1.1:1.1;headDue=now+180;
 }
 function tick(){
  timer=0;if(!active()||reduced.matches)return;const now=performance.now();
  if(now>=headDue){
   if(step>=sequence.length){nextSequence(now);headIndex=0;headAngle=0;headDue=now+650+Math.random()*1600;}
   else{headIndex=sequence[step];headAngle=Math.round(Math.sin(step/Math.max(1,sequence.length-1)*Math.PI)*sway*10)/10;step++;headDue=now+160+Math.random()*70;}
  }
  if(!drag&&!depositing&&now>=coinDue){coinIndex=(coinIndex+1)%MEDIA.coin.count;coinDue=now+65;}
  paint();timer=setTimeout(tick,65);
 }
 function stopDeposit(){
  if(depositFrame)cancelAnimationFrame(depositFrame);depositFrame=0;depositing=false;fallCtx.setTransform(1,0,0,1,0,0);fallCtx.clearRect(0,0,falling.width,falling.height);hit.disabled=false;returnCoin();
 }
 function sync(){
  clearTimeout(timer);timer=0;coin.disabled=busy()||depositing;
  if(!active()){stopCoinSound();hideMenu();drag=null;root.removeAttribute('data-coin-dragging');if(depositing)stopDeposit();return;}
  load();if(!art.getAttribute('src'))art.src=MEDIA.poster;resize();
  if(reduced.matches){headIndex=0;headAngle=0;coinIndex=0;paint();}
  else tick();
  const text=answer.dataset.answer;hit.title=text?text+' — touch the glass to ask again.':'Touch the glass to ask, or drop a coin into its slot.';
 }
 /* Automaton coin-drop sound v1 */
 let coinSound=null;
 function prepareCoinSound(){if(coinSound)return;coinSound=new Audio(MEDIA.coin_sound);coinSound.preload='auto';coinSound.volume=.65;coinSound.loop=false;coinSound.hidden=true;coinSound.dataset.event='automaton_coin_drop';root.append(coinSound);coinSound.load();}
 function playCoinSound(){if(!active())return;prepareCoinSound();try{coinSound.currentTime=0;const playing=coinSound.play();if(playing?.catch)playing.catch(()=>{});}catch(_){} }
 function stopCoinSound(){if(!coinSound)return;coinSound.pause();try{coinSound.currentTime=0;}catch(_){} }
 function deposit(){
  if(!active()||busy()||depositing||!coins?.complete||!coins.naturalWidth)return;
  drag=null;root.removeAttribute('data-coin-dragging');depositing=true;coin.disabled=true;hit.disabled=true;coin.hidden=true;root.dataset.coinState='inserting';
  const from={x:coinX,y:coinY},end=slotPoint(),size=coinSize(),started=performance.now(),duration=reduced.matches?0:650;
  prepareCoinSound();let coinClinkPlayed=false;const coinClink=()=>{if(!coinClinkPlayed){coinClinkPlayed=true;playCoinSound();}};
  function finish(){stopDeposit();root.dataset.coinState='idle';h.ask();coin.disabled=true;}
  if(!duration){coinClink();finish();return;}
  function draw(now){
   depositFrame=0;if(!active()){stopDeposit();return;}
   const t=Math.min(1,(now-started)/duration),align=Math.min(1,t/.42),drop=Math.max(0,(t-.42)/.58),x=from.x+(end.x-from.x)*align,y=from.y+(end.y-size*.48-from.y)*align+drop*size*1.1;
   const dpr=falling.width/root.clientWidth;fallCtx.setTransform(dpr,0,0,dpr,0,0);fallCtx.clearRect(0,0,root.clientWidth,root.clientHeight);fallCtx.save();
   if(t>=.42){coinClink();fallCtx.beginPath();fallCtx.rect(0,0,root.clientWidth,end.y);fallCtx.clip();}
   const c=MEDIA.coin;fallCtx.drawImage(coins,0,0,c.width,c.height,x-size/2,y-size/2,size,size);fallCtx.restore();
   if(t<1)depositFrame=requestAnimationFrame(draw);else finish();
  }
  depositFrame=requestAnimationFrame(draw);
 }
 function localPoint(e){const r=root.getBoundingClientRect();return{x:(e.clientX-r.left)*root.clientWidth/r.width,y:(e.clientY-r.top)*root.clientHeight/r.height};}
 coin.addEventListener('pointerdown',e=>{
  if(e.button!==0||busy()||depositing)return;e.preventDefault();e.stopPropagation();h.front();const p=localPoint(e);drag={id:e.pointerId,start:p,dx:coinX-p.x,dy:coinY-p.y,moved:false};coin.setPointerCapture(e.pointerId);root.dataset.coinDragging='true';root.dataset.coinState='held';coinIndex=0;paint();
 });
 coin.addEventListener('pointermove',e=>{
  if(drag?.id!==e.pointerId)return;e.preventDefault();const p=localPoint(e);if(Math.hypot(p.x-drag.start.x,p.y-drag.start.y)>4)drag.moved=true;coinX=p.x+drag.dx;coinY=p.y+drag.dy;positionCoin();
 });
 function release(e,cancel=false){
  if(drag?.id!==e.pointerId)return;const moved=drag.moved;drag=null;ignoreClickUntil=performance.now()+300;root.removeAttribute('data-coin-dragging');
  const p=slotPoint(),radius=Math.max(20,root.clientWidth*.055),inSlot=Math.abs(coinX-p.x)<=radius&&Math.abs(coinY-p.y)<=radius;
  if(!cancel&&(!moved||inSlot))deposit();else returnCoin();
 }
 coin.addEventListener('pointerup',e=>release(e));coin.addEventListener('pointercancel',e=>release(e,true));coin.addEventListener('lostpointercapture',e=>release(e,true));
 coin.addEventListener('click',e=>{e.preventDefault();if(performance.now()>=ignoreClickUntil)deposit();});
 art.addEventListener('load',()=>{root.dataset.boothReady='true';resize();});
 new MutationObserver(sync).observe(root,{attributes:true,attributeFilter:['hidden','data-phase']});
 document.addEventListener('visibilitychange',sync);reduced.addEventListener?.('change',sync);new ResizeObserver(resize).observe(root);
 window.addEventListener('pagehide',()=>{clearTimeout(timer);stopDeposit();stopCoinSound();});
 root.dataset.boothReady='false';returnCoin();
}};
})();


(function(){
'use strict';
const screen=document.getElementById('screen');if(!screen||document.getElementById('caseyAutomaton'))return;
const MEDIA={"art":"/assets/images/da34ff0ac5f1fcea60ff48aa.webp","reveal":"/assets/audio/59b834072203fbcac7cb06a7.mp3#,Q0FTRVktQVNTRVQ6L2Fzc2V0cy9hdWRpby81OWI4MzQwNzIyMDNmYmNhYzdjYjA2YTcubXAz","icon":"/assets/images/7593d3410abb0e48b9c80a51.svg"},KEY='caseysRoomAutomaton:v1',REVEAL_DELAY=2600;
const ANSWERS=['It is certain','It is decidedly so','Without a doubt','Yes, definitely','You may rely on it','As I see it, yes','Most likely','Outlook good','Yes','Signs point to yes','Reply hazy, try again','Ask again later','Better not tell you now','Cannot predict now','Concentrate and ask again',"Don't count on it",'My reply is no','My sources say no','Outlook not so good','Very doubtful'];
function createAutomatonWriter(host){
 const packed="Q0FTRVktQVNTRVQ6L2Fzc2V0cy9kYXRhLzVmMTdmYzIzOWZhZGRhZjRhODA5YWFjYi5neg==",NS='http://www.w3.org/2000/svg';let library=null,pending=null,svg=null,strokes=[],glyphs=[],tip=null,trail=[],frame=null,start=0,elapsed=0,total=0,complete=null,paused=true,lastPaint=-Infinity,activeIndex=-1,serial=0;
 function node(tag,attrs={}){const n=document.createElementNS(NS,tag);for(const [key,value]of Object.entries(attrs))n.setAttribute(key,String(value));return n;}
 function load(){if(library)return Promise.resolve(library);if(pending)return pending;pending=(async()=>{const bytes=new Uint8Array(await CaseyAssets.arrayBuffer(packed)),stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));library=JSON.parse(await new Response(stream).text());return library;})();return pending;}
 function clear(){if(frame!==null)cancelAnimationFrame(frame);frame=null;svg=null;strokes=[];glyphs=[];tip=null;trail=[];complete=null;paused=true;elapsed=0;host.replaceChildren();}
 function prepare(index,duration,onComplete){
  clear();const art=library[index];activeIndex=index;total=duration;complete=onComplete;svg=node('svg',{viewBox:'0 0 320 270',width:'100%',height:'100%','aria-hidden':'true',class:'automaton-writing'});const defs=node('defs');svg.append(defs);const ink=node('g',{'fill':'#edfaff','stroke':'#edfaff','stroke-width':'.08','stroke-linecap':'round','stroke-linejoin':'round'});svg.append(ink);host.append(svg);let number=0;const uid='automaton-ink-'+(++serial)+'-';
  for(const data of art.g){const id=uid+(number++),mask=node('mask',{id,maskUnits:'userSpaceOnUse',maskContentUnits:'userSpaceOnUse',x:0,y:0,width:320,height:270,'mask-type':'alpha'}),letter=node('path',{d:data.d,'fill-rule':'nonzero',mask:'url(#'+id+')'}),group={letter,last:0};defs.append(mask);ink.append(letter);glyphs.push(group);for(const route of data.s){const path=node('path',{d:route.d,fill:'none',stroke:'#fff','stroke-width':route.w,'stroke-linecap':'round','stroke-linejoin':'round',pathLength:1,'stroke-dasharray':1,'stroke-dashoffset':1,visibility:'hidden'});mask.append(path);strokes.push({path,length:path.getTotalLength(),group,done:false});}group.last=strokes.length-1;}
  for(const data of art.o){const path=node('path',{d:data.d,fill:'none',stroke:'#edfaff','stroke-width':data.w,'stroke-linecap':'round',pathLength:1,'stroke-dasharray':1,'stroke-dashoffset':1,visibility:'hidden'});ink.append(path);strokes.push({path,length:path.getTotalLength(),done:false});}
  const sum=strokes.reduce((n,s)=>n+Math.max(2,s.length),0);let time=0;for(const stroke of strokes){stroke.from=time;time+=Math.max(2,stroke.length)/sum*total;stroke.to=time;}
  const dust=node('g',{class:'automaton-pen-trail'});for(let i=0;i<7;i++){const dot=node('circle',{r:Math.max(.25,1.15-i*.12),fill:i%2?'#e7faff':'#a0d7ff',opacity:0});dust.append(dot);trail.push(dot);}svg.append(dust);
  tip=node('g',{class:'automaton-pen'});tip.append(node('circle',{r:6,fill:'#95d7ff',opacity:'.12'}),node('circle',{r:2.8,fill:'#bbebff',opacity:'.45'}),node('path',{d:'M0 -5L.8 -.8L4.5 0L.8 .8L0 5L-.8 .8L-4.5 0L-.8 -.8Z',fill:'#f4ffff'}),node('circle',{r:1.1,fill:'#fff'}));svg.append(tip);host.dataset.writing='true';host.dataset.progress='0';elapsed=0;lastPaint=-Infinity;paint(0);return svg;
 }
 function finish(notify=true){if(frame!==null)cancelAnimationFrame(frame);frame=null;for(const s of strokes){s.path.setAttribute('visibility','visible');s.path.setAttribute('stroke-dashoffset','0');}for(const g of glyphs)g.letter.removeAttribute('mask');tip?.remove();for(const dot of trail)dot.remove();svg?.querySelector('defs')?.replaceChildren();strokes=[];glyphs=[];trail=[];tip=null;host.dataset.writing='false';host.dataset.progress='1';elapsed=total;paused=true;const cb=complete;complete=null;if(notify)cb?.();}
 function paint(ms){let current=null;for(const s of strokes){if(s.done)continue;if(ms>=s.to){s.path.setAttribute('visibility','visible');s.path.setAttribute('stroke-dashoffset','0');s.done=true;if(s.group&&strokes[s.group.last]===s)s.group.letter.removeAttribute('mask');continue;}if(ms>=s.from){s.path.setAttribute('visibility','visible');const t=Math.max(0,Math.min(1,(ms-s.from)/(s.to-s.from)));s.path.setAttribute('stroke-dashoffset',String(1-t));current={stroke:s,t};}break;}
  if(current&&tip){const p=current.stroke.path.getPointAtLength(current.stroke.length*current.t);for(let i=trail.length-1;i>0;i--){trail[i].setAttribute('cx',trail[i-1].getAttribute('cx')||String(p.x));trail[i].setAttribute('cy',trail[i-1].getAttribute('cy')||String(p.y));trail[i].setAttribute('opacity',String((trail.length-i)*.07));}trail[0].setAttribute('cx',String(p.x));trail[0].setAttribute('cy',String(p.y));trail[0].setAttribute('opacity','.65');tip.setAttribute('transform','translate('+p.x+' '+p.y+')');}host.dataset.progress=String(Math.min(1,ms/total));
 }
 function tick(now){frame=null;if(paused||!svg)return;const ms=elapsed+now-start;if(ms>=total){paint(total);finish();return;}if(now-lastPaint>=1000/30){lastPaint=now;paint(ms);}frame=requestAnimationFrame(tick);}
 function resume(){if(!svg||elapsed>=total||!paused)return;paused=false;start=performance.now();frame=requestAnimationFrame(tick);}
 function pause(){if(paused)return;elapsed=Math.min(total,elapsed+performance.now()-start);paused=true;if(frame!==null)cancelAnimationFrame(frame);frame=null;}
 return{load,prepare,resume,pause,finish,clear,get active(){return !paused;},get index(){return activeIndex;}};
}

function createAutomatonEffects(canvas){
 let ctx=null,frame=null,last=0,lastDraw=-Infinity,time=0,width=0,dpr=1,active=false,moving=false,phase='idle';
 let galaxy=null,cloud=null,cloudCtx=null,cloudTiles=[],lastCloud=-Infinity,noiseGrid=null,spark=null;
 const resolution=144,TAU=Math.PI*2;let seed=4271;
 function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
 // A volume of separate stars: no shared ring, orbit, or closed trail.
 const points=Array.from({length:160},()=>{const angle=rand()*TAU,radius=Math.sqrt(rand())*.94;return{x:Math.cos(angle)*radius,y:Math.sin(angle)*radius,depth:rand(),phase:rand()*TAU,period:1.3+rand()*2.9,large:rand()>.88,r:.45+rand()*.65,bright:.68+rand()*.32};});
 function hash(x,y,z){return noiseGrid[((x&31)<<10)|((y&31)<<5)|(z&31)];}
 function mix(a,b,t){return a+(b-a)*t;}
 function noise(x,y,z){const ix=Math.floor(x),iy=Math.floor(y),iz=Math.floor(z);x-=ix;y-=iy;z-=iz;const sx=x*x*(3-2*x),sy=y*y*(3-2*y),sz=z*z*(3-2*z);return mix(mix(mix(hash(ix,iy,iz),hash(ix+1,iy,iz),sx),mix(hash(ix,iy+1,iz),hash(ix+1,iy+1,iz),sx),sy),mix(mix(hash(ix,iy,iz+1),hash(ix+1,iy,iz+1),sx),mix(hash(ix,iy+1,iz+1),hash(ix+1,iy+1,iz+1),sx),sy),sz);}
 function makeGalaxy(){
  galaxy=document.createElement('canvas');galaxy.width=galaxy.height=384;const g=galaxy.getContext('2d'),c=192,r=165;
  // Uneven dust clouds leave open glass between clusters, rather than outlining circles.
  for(let i=0;i<3400;i++){
   const angle=rand()*TAU,radius=Math.sqrt(rand()),x=Math.cos(angle)*radius,y=Math.sin(angle)*radius;
   const density=.22+.78*Math.pow((Math.sin(x*5.3+y*3.1)+Math.cos(y*6.8-x*2.6)+2)/4,2);
   g.globalAlpha=(1-radius*.55)*density*(.2+rand()*.6);g.fillStyle=i%23===0?'#f4e7c5':i%5===0?'#b3dcf5':'#f2fbff';const s=.22+rand()*.6;g.fillRect(c+x*r,c+y*r,s,s);
  }
 }
 function makeCloud(){
  noiseGrid=Float32Array.from({length:32768},rand);cloud=document.createElement('canvas');cloud.width=cloud.height=resolution;cloudCtx=cloud.getContext('2d');
  // Bake irregular feathered wisps once; animate their flow and blending, not a fixed noise silhouette.
  cloudTiles=Array.from({length:4},(_,k)=>{
   const tile=document.createElement('canvas');tile.width=tile.height=72;const tc=tile.getContext('2d'),image=tc.createImageData(72,72),pixels=image.data;
   for(let y=0;y<72;y++)for(let x=0;x<72;x++){
    const u=(x+.5)/36-1,v=(y+.5)/36-1,n=noise(u*2.2+7,v*2.2+9,k*3.7),detail=noise(u*6+3,v*6+8,k*3.7+1),edge=Math.max(0,1-Math.hypot(u,v)),density=Math.max(0,(n*.76+detail*.24-.25)*2.2),a=Math.pow(edge,.8)*density,i=(y*72+x)*4;
    pixels[i]=k%2?224:202;pixels[i+1]=k%2?205:222;pixels[i+2]=255;pixels[i+3]=Math.round(Math.min(1,a)*250);
   }
   tc.putImageData(image,0,0);return tile;
  });lastCloud=-Infinity;
 }
 function updateCloud(){
  if(time-lastCloud<1/12)return;lastCloud=time;const c=resolution/2,r=resolution*.48;cloudCtx.clearRect(0,0,resolution,resolution);
  for(let i=0;i<16;i++){
   const life=9+(i%3)*1.1,u=(time/life+i/16)%1,envelope=Math.pow(Math.sin(Math.PI*u),1.1),radius=.87*Math.pow(1-u,.8),angle=i*2.39996+time*.12+u*3.5;
   const x=c+Math.cos(angle)*radius*r,y=c+Math.sin(angle)*radius*r*.86,size=resolution*(.27+.22*envelope),blend=(Math.sin(time*.29+i)+1)/2;
   cloudCtx.save();cloudCtx.translate(x,y);cloudCtx.rotate(angle+Math.PI/2+Math.sin(time*.18+i)*.3);cloudCtx.scale(1.65,.72+.15*Math.sin(time*.23+i));
   cloudCtx.globalAlpha=envelope*.98*(1-blend);cloudCtx.drawImage(cloudTiles[i%4],-size/2,-size/2,size,size);
   cloudCtx.globalAlpha=envelope*.98*blend;cloudCtx.drawImage(cloudTiles[(i+1)%4],-size/2,-size/2,size,size);cloudCtx.restore();
  }
  // A smaller passing wisp crosses the center so the flow never settles into a hollow horseshoe.
  const size=resolution*.62;cloudCtx.save();cloudCtx.translate(c+Math.sin(time*.17)*r*.14,c+Math.cos(time*.13)*r*.12);cloudCtx.rotate(time*.16);cloudCtx.globalAlpha=.58;cloudCtx.drawImage(cloudTiles[2],-size/2,-size/2,size,size);cloudCtx.restore();
 }
 function makeSpark(){spark=document.createElement('canvas');spark.width=spark.height=32;const s=spark.getContext('2d'),c=16;const glow=s.createRadialGradient(c,c,0,c,c,13);glow.addColorStop(0,'#c9edff8c');glow.addColorStop(.35,'#93d5ff26');glow.addColorStop(1,'#93d5ff00');s.fillStyle=glow;s.fillRect(0,0,32,32);s.lineWidth=1.1;s.strokeStyle='#f6ffff';s.beginPath();s.moveTo(2,c);s.lineTo(30,c);s.moveTo(c,2);s.lineTo(c,30);s.stroke();s.lineWidth=.65;s.strokeStyle='#c4eaff';s.beginPath();s.moveTo(10,10);s.lineTo(22,22);s.moveTo(10,22);s.lineTo(22,10);s.stroke();s.fillStyle='#fff';s.fillRect(15,15,2,2);}
 function sparkle(x,y,size,alpha){ctx.globalAlpha=alpha;ctx.drawImage(spark,x-size,y-size,size*2,size*2);}
 function draw(){
  if(!ctx||!width)return;const c=width/2,r=width*.48,reading=phase==='writing'||phase==='revealed';ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,width,width);ctx.save();ctx.beginPath();ctx.arc(c,c,r,0,TAU);ctx.clip();updateCloud();
  ctx.save();ctx.translate(c+Math.sin(time*.035)*r*.025,c+Math.cos(time*.03)*r*.025);ctx.rotate(Math.sin(time*.025)*.055);ctx.globalAlpha=reading?.12:.28;ctx.drawImage(galaxy,-r,-r,r*2,r*2);ctx.restore();
  ctx.globalAlpha=phase==='thinking'?1:reading?.62:.9;ctx.imageSmoothingEnabled=true;ctx.drawImage(cloud,0,0,width,width);
  for(const p of points){
   const drift=.018+p.depth*.045,x=c+(p.x+Math.sin(time*(.045+p.depth*.035)+p.phase)*drift)*r,y=c+(p.y+Math.cos(time*(.04+p.depth*.028)+p.phase*1.7)*drift)*r;
   const tw=.25+.75*Math.pow((Math.sin(time*TAU/p.period+p.phase)+1)/2,3),alpha=(.18+tw*.82)*p.bright*(reading?.68:1)*(reading&&Math.abs(p.x)<.65&&Math.abs(p.y)<.45?.45:1),size=Math.max(.65,p.r*width/180);
   ctx.globalAlpha=alpha;ctx.fillStyle='#f3fdff';ctx.fillRect(x-size/2,y-size/2,size,size);if(p.large&&tw>.3)sparkle(x,y,(3+tw*4.5)*width/180,alpha);
  }
  // Brief curling sprays travel inward with the mist, then dissolve. Each has its own lifetime.
  for(let i=0;i<4;i++){
   const age=(time/(12+i*1.7)+i*.273)%1;
   for(let j=35;j>=0;j--){
    const u=age-j*.0045;if(u<=0)continue;const radius=.93*Math.pow(1-u,.72),angle=i*2.39996+time*.12+u*3.5,jitter=.012+j*.00045;
    const x=c+(Math.cos(angle)*radius+Math.sin(i*41+j*7)*jitter)*r,y=c+(Math.sin(angle)*radius*.86+Math.cos(i*31+j*9)*jitter)*r,fade=Math.sin(Math.PI*u)*(1-j/36)*(reading?.4:.95),size=(.5+(j%3)*.17)*width/180;
    ctx.globalAlpha=fade;ctx.fillStyle='#e8f6ff';ctx.fillRect(x,y,size,size);if(j===0)sparkle(x,y,5.5*width/180,fade);else if(j%9===0)sparkle(x,y,3*width/180,fade*.7);
   }
  }
  ctx.restore();ctx.globalAlpha=1;canvas.dataset.frame=String(Math.floor(time*30));
 }
 function resize(){const w=canvas.getBoundingClientRect().width;if(!w)return;if(!ctx)ctx=canvas.getContext('2d');if(!galaxy)makeGalaxy();if(!cloud)makeCloud();if(!spark)makeSpark();width=w;dpr=Math.min(1.5,window.devicePixelRatio||1);const pixels=Math.max(1,Math.round(width*dpr));if(canvas.width!==pixels||canvas.height!==pixels){canvas.width=pixels;canvas.height=pixels;}draw();}
 function tick(now){frame=null;if(!active||!moving)return;if(!last)last=now;time+=Math.min(.08,(now-last)/1000);last=now;if(now-lastDraw>=1000/20){draw();lastDraw=now;}frame=requestAnimationFrame(tick);}
 function setActive(on,animate){if(frame!==null)cancelAnimationFrame(frame);frame=null;active=on;moving=animate;last=0;canvas.dataset.running=String(on&&animate);if(on){resize();if(animate)frame=requestAnimationFrame(tick);}}
 function setPhase(value){phase=value;if(active)draw();}
 function clear(){setActive(false,false);if(ctx)ctx.clearRect(0,0,canvas.width,canvas.height);canvas.width=canvas.height=1;ctx=null;width=0;galaxy=null;cloud=null;cloudCtx=null;cloudTiles=[];noiseGrid=null;spark=null;canvas.dataset.frame='0';}
 return{resize,setActive,setPhase,clear};
}

const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;};
const button=(label,fn,cls,text)=>{const n=el('button',cls,text);n.type='button';n.title=label;n.setAttribute('aria-label',label);if(fn)n.addEventListener('click',fn);return n;};
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));let raw={};try{raw=JSON.parse(localStorage.getItem(KEY)||'{}')||{};}catch(_){}
const position={x:Number.isFinite(raw.x)?clamp(raw.x,0,1):.6,y:Number.isFinite(raw.y)?clamp(raw.y,0,1):.2},reduced=window.matchMedia('(prefers-reduced-motion: reduce)');
let opened=false,frontmost=false,phase='idle',bag=[],lastAnswer='',revealTimer=null,due=0,remaining=REVEAL_DELAY,sound=null,drag=null,writingEpoch=0;
const root=el('section');root.id='caseyAutomaton';root.hidden=true;root.dataset.phase='idle';root.dataset.font='Henny Penny';root.dataset.style='blue-glass';root.dataset.animate='false';root.setAttribute('role','dialog');root.setAttribute('aria-modal','false');root.setAttribute('aria-label','Automaton');
const art=el('img','automaton-art');art.alt='A dark blue crystal ball on a small warm wooden stand';art.draggable=false;
const globe=el('div','automaton-globe');globe.setAttribute('aria-hidden','true');const sky=el('canvas','automaton-sky');globe.append(sky);const effects=createAutomatonEffects(sky);
const answer=el('div','automaton-answer'),hint=el('div','automaton-sr','Think of a question. Touch the glass.'),announcer=el('div','automaton-sr');announcer.setAttribute('role','status');announcer.setAttribute('aria-live','polite');announcer.setAttribute('aria-atomic','true');
const writer=createAutomatonWriter(answer);
const hit=button('Ask the Automaton',ask,'automaton-hit');hit.setAttribute('aria-describedby','automatonHint');hint.id='automatonHint';globe.append(answer,hint);
const stand=el('div','automaton-stand');stand.title='Drag the stand to move Automaton';stand.setAttribute('aria-hidden','true');
const bar=el('div','automaton-controls');const min=button('Minimize Automaton',minimize,'automaton-control','−'),close=button('Close Automaton',closeProgram,'automaton-control','×');bar.append(min,close);
root.append(art,globe,stand,hit,bar,announcer);screen.append(root);
const icon=button('Automaton',null,'icon');icon.id='caseyAutomatonIcon';const iconImg=el('img');iconImg.src=MEDIA.icon;iconImg.alt='';icon.append(iconImg,el('span','','Automaton'));icon.title='Automaton — double-click to open';document.getElementById('icons').append(icon);
const task=button('Automaton',()=>root.hidden||!frontmost?show():minimize(),'tb');task.id='caseyAutomatonTask';task.hidden=true;const taskImg=el('img');taskImg.src=MEDIA.icon;taskImg.alt='';task.append(taskImg,document.createTextNode('Automaton'));document.getElementById('taskbar').insertBefore(task,document.getElementById('tray'));
function savePosition(){try{localStorage.setItem(KEY,JSON.stringify(position));}catch(_){}}
function front(){frontmost=true;root.style.zIndex='14600';task.classList.add('dn');}
function layout(){if(!opened)return;const sw=screen.clientWidth,sh=Math.max(1,screen.clientHeight-32),w=Math.max(1,Math.min(360,sw-12,(sh-10)*4/5)),h=w*5/4;root.style.width=w+'px';root.style.height=h+'px';root.style.left=Math.round(Math.max(0,sw-w)*position.x)+'px';root.style.top=Math.round(Math.max(0,sh-h)*position.y)+'px';root.style.setProperty('--automaton-unit',w/360+'px');effects.resize();}
function stopSound(release=false){if(!sound)return;sound.pause();try{sound.currentTime=0;}catch(_){}if(release){sound.removeAttribute('src');sound.load();sound=null;}}
function prepareSound(){if(sound)return;sound=new Audio();sound.preload='auto';sound.volume=.65;sound.src=MEDIA.reveal;sound.load();}
function playReveal(){if(!opened||root.hidden||document.hidden)return;prepareSound();try{sound.currentTime=0;const playing=sound.play();if(playing?.catch)playing.catch(()=>{});}catch(_){}}
function pick(){if(!bag.length){bag=ANSWERS.slice();for(let i=bag.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[bag[i],bag[j]]=[bag[j],bag[i]];}if(bag.length>1&&bag[bag.length-1]===lastAnswer)[bag[0],bag[bag.length-1]]=[bag[bag.length-1],bag[0]];}lastAnswer=bag.pop();return lastAnswer;}
function setPhase(value){phase=value;root.dataset.phase=value;effects.setPhase(value);const busy=value==='thinking'||value==='writing';root.setAttribute('aria-busy',String(busy));hit.setAttribute('aria-disabled',String(busy));}
async function reveal(){revealTimer=null;remaining=0;if(!opened||root.hidden||document.hidden)return;const epoch=++writingEpoch;try{await writer.load();}catch(_){if(epoch!==writingEpoch||!opened||root.hidden||document.hidden)return;setPhase('revealed');const text=pick();answer.textContent=text;answer.classList.add('fallback');announcer.textContent=text;playReveal();return;}if(epoch!==writingEpoch||!opened||root.hidden||document.hidden)return;const text=pick(),index=ANSWERS.indexOf(text);setPhase('writing');answer.dataset.answer=text;announcer.textContent=text;hint.textContent='The answer is being written.';writer.prepare(index,4500+Math.min(500,text.length*12),()=>{if(!opened)return;setPhase('revealed');hint.textContent='Touch the glass again.';});playReveal();if(reduced.matches)writer.finish();else writer.resume();}
function syncActivity(){const active=opened&&!root.hidden&&!document.hidden;root.dataset.animate=String(active&&!reduced.matches);effects.setActive(active,active&&!reduced.matches);if(!active){if(revealTimer!==null){clearTimeout(revealTimer);revealTimer=null;remaining=Math.max(0,due-Date.now());}writer.pause();stopSound();}else if(phase==='thinking'&&revealTimer===null){due=Date.now()+remaining;revealTimer=setTimeout(reveal,remaining);}else if(phase==='writing'){if(reduced.matches)writer.finish();else writer.resume();}}
function ask(){if(!opened||root.hidden||document.hidden||phase==='thinking'||phase==='writing')return;stopSound();prepareSound();writer.clear();answer.classList.remove('fallback');delete answer.dataset.answer;setPhase('thinking');announcer.textContent='';hint.textContent='The mists are gathering…';remaining=REVEAL_DELAY;syncActivity();}
function show(){opened=true;root.hidden=false;task.hidden=false;if(!art.getAttribute('src'))art.src=MEDIA.art;if(document.fonts)document.fonts.load('36px AutomatonHenny').catch(()=>{});writer.load().then(()=>{root.dataset.inkReady='true';}).catch(()=>{});document.querySelectorAll('#icons .icon').forEach(n=>n.classList.remove('sel'));layout();front();syncActivity();hit.focus({preventScroll:true});}
function minimize(){root.hidden=true;frontmost=false;task.classList.remove('dn');syncActivity();task.focus({preventScroll:true});}
function closeProgram(){writingEpoch++;opened=false;root.hidden=true;task.hidden=true;frontmost=false;task.classList.remove('dn');syncActivity();stopSound(true);writer.clear();effects.clear();answer.classList.remove('fallback');delete answer.dataset.answer;art.removeAttribute('src');setPhase('idle');announcer.textContent='';hint.textContent='Think of a question. Touch the glass.';remaining=REVEAL_DELAY;savePosition();}
icon.addEventListener('mousedown',e=>{e.stopPropagation();document.querySelectorAll('#icons .icon').forEach(n=>n.classList.toggle('sel',n===icon));});icon.addEventListener('dblclick',show);icon.addEventListener('keydown',e=>{e.stopPropagation();if(e.key==='Enter'||e.key===' '){e.preventDefault();show();}});task.addEventListener('keydown',e=>e.stopPropagation());
document.getElementById('startB').addEventListener('click',()=>{const menu=document.getElementById('drop');if(menu.style.display==='none'||menu.querySelector('[data-automaton-menu]'))return;const row=el('div','it');row.dataset.automatonMenu='true';row.append(el('span','','Automaton'),el('span',''));row.addEventListener('mouseup',e=>{e.preventDefault();e.stopPropagation();document.dispatchEvent(new MouseEvent('mousedown',{bubbles:true}));show();});const gba=menu.querySelector('[data-gba-menu]');menu.insertBefore(row,gba?.nextSibling||menu.children[1]||null);const sr=screen.getBoundingClientRect(),br=document.getElementById('startB').getBoundingClientRect(),scale=sr.width/screen.clientWidth||1;menu.style.top=((br.top-sr.top)/scale-menu.offsetHeight)+'px';});
stand.addEventListener('pointerdown',e=>{if(e.button!==0)return;e.preventDefault();front();hit.focus({preventScroll:true});const sr=screen.getBoundingClientRect();drag={id:e.pointerId,x:e.clientX,y:e.clientY,left:root.offsetLeft,top:root.offsetTop,scale:sr.width/screen.clientWidth||1};stand.setPointerCapture(e.pointerId);root.dataset.dragging='true';});
stand.addEventListener('pointermove',e=>{if(drag?.id!==e.pointerId)return;const mx=Math.max(0,screen.clientWidth-root.offsetWidth),my=Math.max(0,screen.clientHeight-32-root.offsetHeight),x=clamp(drag.left+(e.clientX-drag.x)/drag.scale,0,mx),y=clamp(drag.top+(e.clientY-drag.y)/drag.scale,0,my);position.x=mx?x/mx:0;position.y=my?y/my:0;layout();});
for(const type of ['pointerup','pointercancel','lostpointercapture'])stand.addEventListener(type,()=>{if(drag){drag=null;delete root.dataset.dragging;savePosition();}});
root.addEventListener('pointerdown',front);root.addEventListener('keydown',e=>{e.stopPropagation();if(e.key==='Escape'){e.preventDefault();closeProgram();}});for(const type of ['keyup','keypress'])root.addEventListener(type,e=>e.stopPropagation());
screen.addEventListener('pointerdown',e=>{if(opened&&!root.hidden&&!root.contains(e.target)&&!icon.contains(e.target)&&!task.contains(e.target)){frontmost=false;root.style.zIndex='4';task.classList.remove('dn');}},true);
// A delayed buddy reply should not steal the crystal ball's keyboard focus.
let tabbing=false;document.addEventListener('keydown',e=>{if(e.key==='Tab'){tabbing=true;setTimeout(()=>{tabbing=false;},0);}},true);document.addEventListener('focusin',e=>{const modal=document.getElementById('modal');if(frontmost&&!root.hidden&&!tabbing&&root.contains(e.relatedTarget)&&e.target.closest?.('#caseyAIM')&&(!modal||getComputedStyle(modal).display==='none'))e.relatedTarget.focus({preventScroll:true});});
document.addEventListener('visibilitychange',syncActivity);reduced.addEventListener?.('change',syncActivity);window.addEventListener('resize',layout);if(window.ResizeObserver)new ResizeObserver(layout).observe(screen);window.addEventListener('pagehide',()=>{closeProgram();});

window.CaseyAutomatonBooth.install({root,art,globe,answer,hint,hit,stand,icon,task,screen,position,reduced,media:MEDIA,ask,front,effects,savePosition,getPhase:()=>phase,isOpened:()=>opened,setLayout(fn){layout=fn;}});
})();
