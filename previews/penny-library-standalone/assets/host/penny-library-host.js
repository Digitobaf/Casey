/* Casey desktop adapter. One independent window and existing game storage. */
(()=>{'use strict';
const source=document.currentScript?.src;if(!source)return;
const base=new URL('../../',source),style=new URL('penny-library-host.css?v=4',source);
if(!document.querySelector('link[data-penny-host]')){const css=document.createElement('link');css.rel='stylesheet';css.href=style.href;css.dataset.pennyHost='';document.head.append(css);}
function boot(){
 const screen=document.getElementById('screen'),icons=document.getElementById('icons'),taskbar=document.getElementById('taskbar'),tray=document.getElementById('tray');
 if(!screen||!icons||!taskbar||window.CaseyPennyLibrary)return;
 const positionKey='caseysRoomPennyLibrary.window.v1',root=document.createElement('section');root.id='caseyPennyLibrary';root.hidden=true;root.setAttribute('role','group');root.setAttribute('aria-label','The Penny Library');screen.append(root);
 const viewport=document.createElement('div');viewport.className='penny-viewport';root.append(viewport);
 const sideHandles=['left','right'].map(side=>{const handle=document.createElement('div');handle.className='penny-frame-drag penny-frame-drag-'+side;handle.title='Drag the frame';handle.setAttribute('aria-hidden','true');viewport.append(handle);return handle;});
 const resizeHandle=document.createElement('button');resizeHandle.className='penny-host-resize';resizeHandle.type='button';resizeHandle.setAttribute('aria-label','Resize The Penny Library');resizeHandle.title='Drag to resize; scroll the scene when enlarged';root.append(resizeHandle);
 const icon=document.createElement('button');icon.id='caseyPennyLibraryIcon';icon.className='icon';icon.type='button';icon.title='The Penny Library';
 const image=new Image();image.src=new URL('assets/art/brick-frame-original/brick%20frame.png',base).href;image.alt='';const label=document.createElement('span');label.textContent='The Penny Library';icon.append(image,label);icons.append(icon);
 const task=document.createElement('button');task.id='caseyPennyLibraryTask';task.className='tb';task.type='button';task.hidden=true;task.setAttribute('aria-label','Restore The Penny Library');task.append(image.cloneNode(),document.createTextNode('The Penny Library'));taskbar.insertBefore(task,tray);
 const ratio=1192/1320;let frame=null,ready=false,mode='closed',drag=null,bounds=null,expanded=false,normalBounds=null,expandedBounds=null;
 const valid=b=>b&&['left','top','width'].every(k=>Number.isFinite(b[k]))&&b.width>0;
 const limits=()=>expanded?{w:innerWidth-16,h:innerHeight-16,x:8,y:8}:{w:screen.clientWidth,h:Math.max(120,screen.clientHeight-(taskbar.offsetHeight||32)),x:0,y:0};
 function save(){try{localStorage.setItem(positionKey,JSON.stringify({...bounds,version:2,expanded,normalBounds,expandedBounds}));}catch{}}
 function place(next,remember=true){
  const l=limits(),max=expanded?Math.max(640,Math.min(4096,innerWidth*2.5)):Math.max(1,Math.min(l.w,l.h*ratio)),width=Math.min(max,Math.max(Math.min(320,max),next.width)),height=width/ratio,viewWidth=Math.min(width,l.w),viewHeight=Math.min(height,l.h);
  bounds={left:Math.max(l.x,Math.min(l.x+l.w-viewWidth,next.left)),top:Math.max(expanded?100-viewHeight:l.y,Math.min(l.y+l.h-viewHeight,next.top)),width,height};
  Object.assign(root.style,{left:bounds.left+'px',top:bounds.top+'px',width:viewWidth+'px',height:viewHeight+'px'});if(frame)Object.assign(frame.style,{width:width+'px',height:height+'px'});root.classList.toggle('penny-scrolls',width>viewWidth+1||height>viewHeight+1);
  sideHandles.forEach((handle,i)=>Object.assign(handle.style,{left:width*(i?.87:.08)+'px',right:'auto',top:height*.24+'px',bottom:'auto',width:width*.05+'px',height:height*.73+'px'}));
  if(expanded)expandedBounds={...bounds};else normalBounds={...bounds};if(remember)save();
 }
 function front(){root.style.zIndex='14760';task.classList.add('dn');}
 function send(action){action=({minimized:'minimize',closed:'close'})[action]||action;if(ready)frame.contentWindow.postMessage({type:'casey-penny-library-host',action},location.origin);}
 function revealPopover(){if(!root.matches(':popover-open'))root.showPopover();}
 function expand(fill=true){
  if(expanded||typeof root.showPopover!=='function')return;
  const r=root.getBoundingClientRect();normalBounds={...bounds};expanded=true;root.setAttribute('popover','manual');root.classList.add('penny-expanded');revealPopover();
  const width=Math.min(innerWidth-16,(innerHeight-16)*ratio);place(fill?{width,left:(innerWidth-width)/2,top:(innerHeight-width/ratio)/2}:{left:r.left,top:r.top,width:r.width});front();
 }
 function restoreDesktop(){if(!expanded)return;expandedBounds={...bounds};if(root.matches(':popover-open'))root.hidePopover();root.removeAttribute('popover');root.classList.remove('penny-expanded');expanded=false;place(normalBounds);front();}
 function toggleExpand(){if(expanded)restoreDesktop();else expand();}
 function show(){
  if(!frame){
   let saved;try{saved=JSON.parse(localStorage.getItem(positionKey));}catch{}
   const l=limits(),width=Math.min(760,l.w*.94,l.h*.96*ratio);normalBounds=valid(saved?.normalBounds)?saved.normalBounds:valid(saved)&&!saved.expanded?saved:{width,left:(l.w-width)/2,top:(l.h-width/ratio)/2};expandedBounds=valid(saved?.expandedBounds)?saved.expandedBounds:null;place(normalBounds,false);
   frame=document.createElement('iframe');frame.title='The Penny Library';frame.allow='autoplay';frame.src=new URL('Penny-Library-Window.html?v=25',base).href;viewport.append(frame);root.hidden=false;
   // Existing desktop-sized saves open larger once; subsequent choices are retained.
   if(saved?.version!==2||saved.expanded){const previous=expandedBounds;expand();if(previous&&saved?.version===2)place(previous);}
  }
  root.hidden=false;task.hidden=false;mode='open';if(expanded){revealPopover();place(expandedBounds);}front();send('show');save();
 }
 function hide(next){if(!frame)return;send(next);if(root.matches(':popover-open'))root.hidePopover();root.hidden=true;mode=next;task.hidden=next==='closed';task.classList.remove('dn');}
 function beginDrag(d){
  front();if(!expanded)expand(false);
  drag={mode:d.mode||'move',x:d.x,y:d.y,b:{...bounds},scale:expanded?1:screen.getBoundingClientRect().width/screen.clientWidth};
 }
 function moveDrag(d){if(!drag)return;const dx=(d.x-drag.x)/drag.scale,dy=(d.y-drag.y)/drag.scale;if(drag.mode==='resize'){const dw=(dx+dy/ratio)/(1+1/(ratio*ratio));place({...drag.b,width:drag.b.width+dw});}else place({...drag.b,left:drag.b.left+dx,top:drag.b.top+dy});}
 icon.addEventListener('mousedown',e=>{e.stopPropagation();document.querySelectorAll('#icons .icon').forEach(n=>n.classList.toggle('sel',n===icon));});icon.addEventListener('dblclick',show);icon.addEventListener('keydown',e=>{e.stopPropagation();if(['Enter',' '].includes(e.key)){e.preventDefault();show();}});
 task.addEventListener('mousedown',e=>e.preventDefault());task.addEventListener('keydown',e=>e.stopPropagation());task.addEventListener('click',()=>root.hidden||!task.classList.contains('dn')?show():hide('minimized'));
 document.getElementById('startB')?.addEventListener('click',()=>{const menu=document.getElementById('drop');if(!menu||menu.querySelector('[data-penny-library-menu]'))return;const entry=document.createElement('div');entry.className='it';entry.dataset.pennyLibraryMenu='true';const title=document.createElement('span');title.textContent='The Penny Library';entry.append(title,document.createElement('span'));entry.addEventListener('mouseup',e=>{e.preventDefault();e.stopPropagation();document.body.dispatchEvent(new MouseEvent('mousedown',{bubbles:true}));show();});menu.insertBefore(entry,menu.querySelector('[data-lara-menu]')||menu.lastElementChild);});
 addEventListener('message',e=>{
  if(e.origin!==location.origin||e.source!==frame?.contentWindow||e.data?.type!=='casey-penny-library')return;
  const d=e.data;
  if(d.action==='ready'){ready=true;send(root.hidden?mode:'show');}
  else if(d.action==='front')front();else if(d.action==='minimize')hide('minimized');else if(d.action==='close')hide('closed');
  else if(d.action==='toggleExpand')toggleExpand();else if(d.action==='restoreDesktop')restoreDesktop();
  else if(d.action==='dragStart')beginDrag(d);else if(d.action==='dragMove')moveDrag(d);else if(d.action==='dragEnd')drag=null;
  else if(d.action==='resizeBy'){if(!expanded)expand(false);place({...bounds,width:bounds.width+Number(d.width||0)});}
 });
 for(const [handle,mode] of [[resizeHandle,'resize'],...sideHandles.map(handle=>[handle,'move'])]){
  handle.addEventListener('pointerdown',e=>{if(e.button!==0)return;e.preventDefault();e.stopPropagation();beginDrag({mode,x:e.clientX,y:e.clientY});handle.setPointerCapture(e.pointerId);handle.dataset.pointer=String(e.pointerId);handle.classList.add('dragging');});
  handle.addEventListener('pointermove',e=>{if(handle.dataset.pointer===String(e.pointerId))moveDrag({x:e.clientX,y:e.clientY});});
  for(const event of ['pointerup','pointercancel','lostpointercapture'])handle.addEventListener(event,e=>{if(handle.dataset.pointer!==String(e.pointerId))return;delete handle.dataset.pointer;handle.classList.remove('dragging');drag=null;});
 }
 resizeHandle.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();e.stopPropagation();restoreDesktop();return;}if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key))return;e.preventDefault();e.stopPropagation();if(!expanded)expand(false);place({...bounds,width:bounds.width+(['ArrowLeft','ArrowUp'].includes(e.key)?-1:1)*(e.shiftKey?72:24)});});
 document.addEventListener('pointerdown',e=>{if(!root.contains(e.target)&&!icon.contains(e.target)&&!task.contains(e.target)){root.style.zIndex='4';task.classList.remove('dn');}});
 addEventListener('resize',()=>{if(bounds)place(bounds);});
 window.CaseyPennyLibrary=Object.freeze({show,minimize:()=>hide('minimized'),close:()=>hide('closed'),expand:()=>{show();if(!expanded)expand();},restore:restoreDesktop,status:()=>({mode,ready,expanded,bounds:{...bounds},normalBounds:{...normalBounds},frameCreated:!!frame})});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot,{once:true});else boot();
})();
