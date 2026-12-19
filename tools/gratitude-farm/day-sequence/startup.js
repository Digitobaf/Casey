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
