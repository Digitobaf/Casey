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
