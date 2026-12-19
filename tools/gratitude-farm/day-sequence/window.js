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
  if(e.target!==resize||!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)||maximized)return;
  e.preventDefault();e.stopImmediatePropagation();const r=rect();if(e.key==='ArrowLeft')r.width-=16;if(e.key==='ArrowRight')r.width+=16;if(e.key==='ArrowUp')r.height-=16;if(e.key==='ArrowDown')r.height+=16;r.width=Math.max(280,Math.min(innerWidth-r.left,r.width));r.height=Math.max(240,Math.min(innerHeight-r.top,r.height));size(r);
 },true);
 document.querySelector('#full').onclick=()=>{if(document.fullscreenElement)document.exitFullscreen();else root.requestFullscreen?.().catch(()=>{});};
 document.addEventListener('fullscreenchange',fitWindow);
 window.FarmWindow={status:()=>({mode,maximized,bounds:rect()}),show,minimize:()=>hide('minimized'),close:()=>hide('closed')};
})();
