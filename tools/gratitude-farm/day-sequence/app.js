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
