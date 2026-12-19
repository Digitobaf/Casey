/* Same-origin host bridge. Standalone preferences and media logic stay intact. */
(()=>{'use strict';
const root=document.querySelector('#sims-pomodoro-preview');let last='';
function layout(force=false){
 const base=root.getBoundingClientRect(),boxes=['.sp-object','.sp-panel'].map(sel=>{const r=root.querySelector(sel).getBoundingClientRect();return{x:r.x,y:r.y,width:r.width,height:r.height};});
 for(const sel of['.sp-catalog','.sp-settings','.sp-object-preview']){const e=root.querySelector(sel);if(!e.hidden){const r=e.getBoundingClientRect();boxes.push({x:r.x,y:r.y,width:r.width,height:r.height});}}
 const info={width:Math.ceil(Math.max(...boxes.map(b=>b.x+b.width))),height:Math.ceil(Math.max(base.height,...boxes.map(b=>b.y+b.height))),boxes};const key=JSON.stringify(info);if(key===last&&force!==true)return;last=key;window.dispatchEvent(new CustomEvent('simpom:layout',{detail:info}));
}
window.SimPomWidget={layout};new ResizeObserver(layout).observe(root);new MutationObserver(layout).observe(root,{subtree:true,attributes:true,attributeFilter:['hidden','style','data-mode']});layout();
})();
