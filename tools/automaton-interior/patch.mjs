import {patchJS as previousPatch,CSS as previousCSS} from '../automaton-render-fix/install.mjs';
export const CSS=`\n/* Automaton cloth interior and centered glass v1 */
#caseyAutomaton .automaton-hit:focus,#caseyAutomaton .automaton-hit:focus-visible{outline:0;outline-offset:0}
#caseyAutomaton .automaton-coin-slot{opacity:0;background:transparent;box-shadow:none}
#caseyAutomaton[data-coin-dragging] .automaton-coin-slot{opacity:1;outline:1px dotted #ffe5aa;outline-offset:3px}
#caseyAutomaton:has(.automaton-hit:focus-visible) .automaton-coin-slot{opacity:1;outline:none;background:#e6c77688;box-shadow:0 0 3px #f6dfa688}
`;
const OLD_OPENING='  ctx.save();ctx.beginPath();ctx.moveTo(641,505);ctx.bezierCurveTo(570,600,450,740,350,807);ctx.bezierCurveTo(390,940,421,1050,445,1165);ctx.lineTo(808,1165);ctx.bezierCurveTo(840,1020,863,910,902,807);ctx.bezierCurveTo(805,730,710,585,641,505);ctx.closePath();ctx.clip();';
const GEOMETRY=`
 const glassBox=MEDIA.ball_box;
 for(const node of [globe,hit]){node.style.left=(glassBox.x/W*100)+'%';node.style.top=(glassBox.y/H*100)+'%';node.style.width=(glassBox.size/W*100)+'%';}
 slot.style.left=((glassBox.x+glassBox.size*(MEDIA.ball_slot.x-.08))/W*100)+'%';slot.style.top=((glassBox.y+glassBox.size*MEDIA.ball_slot.y)/H*100)+'%';slot.style.width=(glassBox.size*.16/W*100)+'%';slot.style.height=(glassBox.size*.008/H*100)+'%';
`;
const CLOTH=`
   clothBacking=document.createElement('canvas');clothBacking.width=795;clothBacking.height=755;
   const tile=document.createElement('canvas');tile.width=160;tile.height=755;const tx=tile.getContext('2d');tx.drawImage(tent,252,538,40,82,0,0,80,755);tx.save();tx.translate(160,0);tx.scale(-1,1);tx.drawImage(tent,252,538,40,82,0,0,80,755);tx.restore();
   const cc=clothBacking.getContext('2d');cc.fillStyle=cc.createPattern(tile,'repeat');cc.fillRect(0,0,795,755);const shade=cc.createLinearGradient(0,0,0,755);shade.addColorStop(0,'#10051e66');shade.addColorStop(1,'#10051e22');cc.fillStyle=shade;cc.fillRect(0,0,795,755);
   `;
const BALL_PAINT=`  ctx.restore();
  if(ball?.complete&&ball.naturalWidth){const b=MEDIA.ball_box,source=MEDIA.ball_source;ctx.save();ctx.beginPath();ctx.arc(b.x+b.size/2,b.y+b.size/2,b.size/2,0,Math.PI*2);ctx.clip();ctx.drawImage(ball,source.x,source.y,source.width,source.height,b.x,b.y,b.size,b.size);ctx.restore();}
  if(tentRaster)ctx.drawImage(tentRaster,0,0,W,H);`;
export const PATCHES=[
 ['let head=null,coins=null,tent=null,tentRaster=null,loading=false','let head=null,coins=null,tent=null,tentRaster=null,ball=null,clothBacking=null,loading=false'],
 [' const W=MEDIA.width,H=MEDIA.height,headSpec=MEDIA.head;',' const W=MEDIA.width,H=MEDIA.height,headSpec=MEDIA.head;'+GEOMETRY],
 [' const slotPoint=()=>({x:root.clientWidth*.4984,y:root.clientHeight*.752});',' const slotPoint=()=>({x:root.clientWidth*(glassBox.x+glassBox.size*MEDIA.ball_slot.x)/W,y:root.clientHeight*(glassBox.y+glassBox.size*MEDIA.ball_slot.y)/H});'],
 [OLD_OPENING,'  ctx.save();ctx.beginPath();ctx.rect(235,435,795,755);ctx.clip();'],
 ["  ctx.fillStyle='#17173d';ctx.fillRect(330,490,600,680);","  if(clothBacking)ctx.drawImage(clothBacking,235,435,795,755);else{ctx.fillStyle='#302044';ctx.fillRect(235,435,795,755);}"],
 ['  ctx.restore();if(tentRaster)ctx.drawImage(tentRaster,0,0,W,H);',BALL_PAINT],
 ['head=new Image();coins=new Image();tent=new Image();head.onload=paint;coins.onload=paint;','head=new Image();coins=new Image();tent=new Image();ball=new Image();head.onload=paint;coins.onload=paint;ball.onload=()=>{root.dataset.ballReady="true";paint();};'],
 ["tc.putImageData(data,0,0);root.dataset.tentReady='true';paint();","tc.putImageData(data,0,0);"+CLOTH+"root.dataset.tentReady='true';paint();"],
 ['head.onerror=fail;coins.onerror=fail;','head.onerror=fail;coins.onerror=fail;tent.onerror=fail;ball.onerror=fail;'],
 ['head.src=MEDIA.head_atlas;coins.src=MEDIA.coin_atlas;tent.src=MEDIA.tent;','head.src=MEDIA.head_atlas;coins.src=MEDIA.coin_atlas;tent.src=MEDIA.tent;ball.src=MEDIA.ball;'],
];
export function patchJS(source,config){
 let out=previousPatch(source,config);
 for(const[a,b]of PATCHES){if(out.includes(b))continue;if(out.split(a).length!==2)throw Error('The installed Automaton interior needs reconciliation. No files changed.');out=out.replace(a,b);}
 const m=out.match(/^const MEDIA=(\{[^\r\n]+\});$/m);if(!m)throw Error('Missing Automaton artwork configuration. No files changed.');const meta=JSON.parse(m[1]);for(const key of ['ball','ball_box','ball_source','ball_slot'])meta[key]=config[key];return out.replace(m[1],JSON.stringify(meta));
}
export function patchCSS(source){let out=source;if(!out.includes(previousCSS))out+=previousCSS;if(!out.includes(CSS)){if(out.includes('Automaton cloth interior and centered glass v1'))throw Error('A different interior update exists. No files changed.');out+=CSS;}return out;}
