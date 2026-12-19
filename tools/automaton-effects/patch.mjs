export const PATCHES=[
  [
    "  if(tentRaster)ctx.drawImage(tentRaster,0,0,W,H);",
    "  // The front lip overlaps the glass so the sphere sits inside the gold cradle.\n  if(base?.complete&&base.naturalWidth){const b=MEDIA.base_box,s=MEDIA.base_source;ctx.save();ctx.beginPath();ctx.rect(b.x,b.y+b.height*.38,b.width,b.height*.62);ctx.clip();ctx.drawImage(base,s.x,s.y,s.width,s.height,b.x,b.y,b.width,b.height);ctx.restore();}\n  if(tentRaster)ctx.drawImage(tentRaster,0,0,W,H);"
  ],
  [
    "length:520",
    "length:160"
  ],
  [
    "large:rand()>.8",
    "large:rand()>.88"
  ],
  [
    "density=Math.max(0,(n*.76+detail*.24-.25)*1.7)",
    "density=Math.max(0,(n*.76+detail*.24-.25)*2.2)"
  ],
  [
    "pixels[i]=k%2?198:169;pixels[i+1]=k%2?181:200;pixels[i+2]=255;pixels[i+3]=Math.round(a*210)",
    "pixels[i]=k%2?224:202;pixels[i+1]=k%2?205:222;pixels[i+2]=255;pixels[i+3]=Math.round(Math.min(1,a)*250)"
  ],
  [
    "for(let i=0;i<12;i++){",
    "for(let i=0;i<16;i++){"
  ],
  [
    "const life=15+(i%3)*1.3,u=(time/life+i/12)%1",
    "const life=9+(i%3)*1.1,u=(time/life+i/16)%1"
  ],
  [
    "envelope*.78",
    "envelope*.98"
  ],
  [
    "cloudCtx.globalAlpha=.35;",
    "cloudCtx.globalAlpha=.58;"
  ],
  [
    "ctx.globalAlpha=phase==='thinking'?.83:reading?.32:.6;",
    "ctx.globalAlpha=phase==='thinking'?1:reading?.62:.9;"
  ],
  [
    "alpha=(.36+tw*.64)*p.bright*(reading?.42:.92),size=p.r*width/320",
    "alpha=(.18+tw*.82)*p.bright*(reading?.68:1)*(reading&&Math.abs(p.x)<.65&&Math.abs(p.y)<.45?.45:1),size=Math.max(.65,p.r*width/180)"
  ],
  [
    "(2.1+tw*3.1)*width/320",
    "(3+tw*4.5)*width/180"
  ],
  [
    "(reading?.2:.78),size=(.5+(j%3)*.17)*width/320",
    "(reading?.4:.95),size=(.5+(j%3)*.17)*width/180"
  ],
  [
    "sparkle(x,y,4*width/320,fade)",
    "sparkle(x,y,5.5*width/180,fade)"
  ],
  [
    "sparkle(x,y,2.5*width/320,fade*.7)",
    "sparkle(x,y,3*width/180,fade*.7)"
  ]
];
export const CSS="\n/* Automaton foreground cradle and stronger interior effects v1 */\n#caseyAutomaton .automaton-sky{mask-image:linear-gradient(to bottom,#000 91%,transparent 94%)}\n";
export function patchJS(source){
 if(!source.includes('base.src=MEDIA.ball_base;'))throw Error('Install the Automaton Base update first. No files changed.');
 let out=source;
 for(const[a,b]of PATCHES){if(out.includes(b))continue;if(!out.includes(a))throw Error('The installed Automaton needs reconciliation. No files changed.');out=out.split(a).join(b);}
 return out;
}
export function patchCSS(source){if(source.includes(CSS))return source;if(source.includes('Automaton foreground cradle and stronger interior effects v1'))throw Error('A different effects update exists. No files changed.');return source+CSS;}
