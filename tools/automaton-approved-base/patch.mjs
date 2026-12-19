export const PATCHES=[
  [
    "  if(base?.complete&&base.naturalWidth){const b=MEDIA.base_box,s=MEDIA.base_source;ctx.save();ctx.filter=\"saturate(.45) brightness(.72)\";ctx.drawImage(base,s.x,s.y,s.width,s.height,b.x,b.y,b.width,b.height);ctx.restore();}",
    "  if(base?.complete&&base.naturalWidth){const b=MEDIA.base_box,s=MEDIA.base_source;ctx.drawImage(base,s.x,s.y,s.width,s.height,b.x,b.y,b.width,b.height);}"
  ],
  [
    "  // A curved contact edge follows the lower hemisphere, leaving the glass round.\n  if(base?.complete&&base.naturalWidth){const b=MEDIA.base_box,s=MEDIA.base_source,g=MEDIA.ball_box,r=g.size/2,cx=g.x+r,cy=g.y+r-5;ctx.save();ctx.beginPath();ctx.moveTo(cx-r,cy);ctx.arc(cx,cy,r,Math.PI,0,true);ctx.lineTo(cx+r,b.y+b.height);ctx.lineTo(cx-r,b.y+b.height);ctx.closePath();ctx.clip();ctx.filter=\"saturate(.45) brightness(.72)\";ctx.drawImage(base,s.x,s.y,s.width,s.height,b.x,b.y,b.width,b.height);ctx.filter=\"none\";ctx.beginPath();ctx.arc(cx,cy,r,Math.PI,0,true);ctx.strokeStyle=\"#24142b38\";ctx.lineWidth=2;ctx.stroke();ctx.restore();}",
    ""
  ],
  [
    "  if(tentRaster)ctx.drawImage(tentRaster,0,0,W,H);",
    "  if(tentRaster)ctx.drawImage(tentRaster,0,0,W,H);\n  // The front half of the actual seat wraps over the bottom of the glass.\n  if(base?.complete&&base.naturalWidth){const b=MEDIA.base_box,s=MEDIA.base_source,cx=b.x+b.width/2,cy=b.y+b.height*.12,rx=b.width*.35,ry=b.height*.12;ctx.save();ctx.beginPath();ctx.moveTo(b.x,cy);ctx.lineTo(cx-rx,cy);ctx.ellipse(cx,cy,rx,ry,0,Math.PI,0,true);ctx.lineTo(b.x+b.width,cy);ctx.lineTo(b.x+b.width,b.y+b.height);ctx.lineTo(b.x,b.y+b.height);ctx.closePath();ctx.clip();ctx.drawImage(base,s.x,s.y,s.width,s.height,b.x,b.y,b.width,b.height);ctx.restore();}"
  ]
];
export const EARLIER_FRONT="  // The front lip overlaps the glass so the sphere sits inside the gold cradle.\n  if(base?.complete&&base.naturalWidth){const b=MEDIA.base_box,s=MEDIA.base_source;ctx.save();ctx.beginPath();ctx.rect(b.x,b.y+b.height*.38,b.width,b.height*.62);ctx.clip();ctx.drawImage(base,s.x,s.y,s.width,s.height,b.x,b.y,b.width,b.height);ctx.restore();}";
export function patchJS(source,config){
 let out=source;
 if(!out.includes('// The front half of the actual seat wraps over the bottom of the glass.')){
  for(let i=0;i<PATCHES.length;i++){let[a,b]=PATCHES[i];if(i===0&&out.includes(b))continue;if(i===1&&!out.includes(a)&&out.includes(EARLIER_FRONT))a=EARLIER_FRONT;if(out.split(a).length!==2)throw Error('The installed Automaton needs reconciliation. No files changed.');out=out.replace(a,b);}
 }
 const m=out.match(/^const MEDIA=(\{[^\r\n]+\});$/m);if(!m)throw Error('Missing Automaton artwork configuration. No files changed.');const meta=JSON.parse(m[1]);for(const key of ['ball_base','base_box','base_source'])meta[key]=config[key];return out.replace(m[1],JSON.stringify(meta));
}
