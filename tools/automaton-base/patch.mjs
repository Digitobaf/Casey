export const PATCHES=[
 ['ball=null,clothBacking=null,loading=false','ball=null,base=null,clothBacking=null,loading=false'],
 ['  if(ball?.complete&&ball.naturalWidth){','  if(base?.complete&&base.naturalWidth){const b=MEDIA.base_box,s=MEDIA.base_source;ctx.drawImage(base,s.x,s.y,s.width,s.height,b.x,b.y,b.width,b.height);}\n  if(ball?.complete&&ball.naturalWidth){'],
 ['tent=new Image();ball=new Image();head.onload=paint;','tent=new Image();ball=new Image();base=new Image();base.onload=()=>{root.dataset.baseReady="true";paint();};head.onload=paint;'],
 ['tent.onerror=fail;ball.onerror=fail;','tent.onerror=fail;ball.onerror=fail;base.onerror=fail;'],
 ['tent.src=MEDIA.tent;ball.src=MEDIA.ball;','tent.src=MEDIA.tent;ball.src=MEDIA.ball;base.src=MEDIA.ball_base;'],
];
export function patchJS(source,config){
 let out=source;
 if(!out.includes('const glassBox=MEDIA.ball_box;'))throw Error('Install the Automaton Interior update first. No files changed.');
 for(const[a,b]of PATCHES){if(out.includes(b))continue;if(out.split(a).length!==2)throw Error('The installed Automaton needs reconciliation. No files changed.');out=out.replace(a,b);}
 const m=out.match(/^const MEDIA=(\{[^\r\n]+\});$/m);if(!m)throw Error('Missing Automaton artwork configuration. No files changed.');const meta=JSON.parse(m[1]);for(const key of ['ball_base','base_box','base_source'])meta[key]=config[key];return out.replace(m[1],JSON.stringify(meta));
}
