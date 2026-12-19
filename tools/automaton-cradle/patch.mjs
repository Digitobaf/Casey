export const PATCHES=[
  [
    "  if(base?.complete&&base.naturalWidth){const b=MEDIA.base_box,s=MEDIA.base_source;ctx.drawImage(base,s.x,s.y,s.width,s.height,b.x,b.y,b.width,b.height);}",
    "  if(base?.complete&&base.naturalWidth){const b=MEDIA.base_box,s=MEDIA.base_source;ctx.save();ctx.filter=\"saturate(.45) brightness(.72)\";ctx.drawImage(base,s.x,s.y,s.width,s.height,b.x,b.y,b.width,b.height);ctx.restore();}"
  ],
  [
    "  // The front lip overlaps the glass so the sphere sits inside the gold cradle.\n  if(base?.complete&&base.naturalWidth){const b=MEDIA.base_box,s=MEDIA.base_source;ctx.save();ctx.beginPath();ctx.rect(b.x,b.y+b.height*.38,b.width,b.height*.62);ctx.clip();ctx.drawImage(base,s.x,s.y,s.width,s.height,b.x,b.y,b.width,b.height);ctx.restore();}",
    "  // A curved contact edge follows the lower hemisphere, leaving the glass round.\n  if(base?.complete&&base.naturalWidth){const b=MEDIA.base_box,s=MEDIA.base_source,g=MEDIA.ball_box,r=g.size/2,cx=g.x+r,cy=g.y+r-5;ctx.save();ctx.beginPath();ctx.moveTo(cx-r,cy);ctx.arc(cx,cy,r,Math.PI,0,true);ctx.lineTo(cx+r,b.y+b.height);ctx.lineTo(cx-r,b.y+b.height);ctx.closePath();ctx.clip();ctx.filter=\"saturate(.45) brightness(.72)\";ctx.drawImage(base,s.x,s.y,s.width,s.height,b.x,b.y,b.width,b.height);ctx.filter=\"none\";ctx.beginPath();ctx.arc(cx,cy,r,Math.PI,0,true);ctx.strokeStyle=\"#24142b38\";ctx.lineWidth=2;ctx.stroke();ctx.restore();}"
  ]
];
export function patchJS(source){let out=source;for(const[a,b]of PATCHES){if(out.includes(b))continue;if(out.split(a).length!==2)throw Error('The installed Automaton needs reconciliation. No files changed.');out=out.replace(a,b);}return out;}
