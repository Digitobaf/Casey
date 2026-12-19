/* Ground coordinates are separate from the background artwork and sprite poses. */
(()=>{
 'use strict';
 const yard=[[62,138],[117,113],[166,104],[182,91],[189,50],[211,47],[212,83],[269,112],[290,117],[335,117],[335,142],[322,153],[328,179],[260,219],[134,219],[88,196],[61,178]];
 const structures={
  house:[[25,58],[106,0],[173,47],[172,94],[96,127],[41,111]],
  barn:[[213,0],[340,0],[340,77],[333,95],[287,109],[214,79]],
  crates:[[301,94],[329,78],[343,86],[343,99],[316,114],[301,104]],
  mailbox:[[160,80],[178,82],[178,101],[160,101]],
  trough:[[243,150],[261,140],[280,147],[280,160],[257,172],[243,163]],
  coop:[[268,148],[310,126],[332,153],[331,180],[287,197],[268,180]],
  tomatoes:[[49,167],[84,139],[119,160],[84,185]],
  corn:[[88,194],[137,158],[178,180],[126,208]]
 };
 function inside(x,y,points){let yes=false;for(let i=0,j=points.length-1;i<points.length;j=i++){const a=points[i],b=points[j];if((a[1]>y)!==(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])yes=!yes;}return yes;}
 function edgeDistance(x,y,a,b,rx,ry){const ax=(a[0]-x)/rx,ay=(a[1]-y)/ry,bx=(b[0]-x)/rx,by=(b[1]-y)/ry,dx=bx-ax,dy=by-ay,t=Math.max(0,Math.min(1,-(ax*dx+ay*dy)/(dx*dx+dy*dy)));return Math.hypot(ax+t*dx,ay+t*dy);}
 function clear(x,y,rx=7,ry=3){
  if(!inside(x,y,yard))return false;
  for(let i=0;i<yard.length;i++)if(edgeDistance(x,y,yard[i],yard[(i+1)%yard.length],rx,ry)<1)return false;
  for(const polygon of Object.values(structures)){
   if(inside(x,y,polygon))return false;
   for(let i=0;i<polygon.length;i++)if(edgeDistance(x,y,polygon[i],polygon[(i+1)%polygon.length],rx,ry)<1)return false;
  }
  return true;
 }
 function segment(x1,y1,x2,y2,rx=7,ry=3,extra=()=>true){const distance=Math.hypot(x2-x1,y2-y1),steps=Math.max(1,Math.ceil(distance));for(let i=0;i<=steps;i++){const t=i/steps,x=x1+(x2-x1)*t,y=y1+(y2-y1)*t;if(!clear(x,y,rx,ry)||!extra(x,y))return false;}return true;}
 function path(from,to,rx,ry){
  if(segment(from.x,from.y,to.x,to.y,rx,ry))return [{...to}];
  const nodes=[{x:from.x,y:from.y,cost:0,score:0,u:0,v:0}],seen=new Map(),parents=new Map(),key=(u,v)=>u+','+v;let goal=null;
  for(let count=0;nodes.length&&count<6000;count++){
   nodes.sort((a,b)=>a.score-b.score);const p=nodes.shift(),pk=key(p.u,p.v);
   if(Math.hypot(p.x-to.x,p.y-to.y)<8&&segment(p.x,p.y,to.x,to.y,rx,ry)){goal=p;break;}
   for(const [du,dv]of [[1,0],[-1,0],[0,1],[0,-1]]){const u=p.u+du,v=p.v+dv,x=from.x+3*(u-v),y=from.y+1.5*(u+v),k=key(u,v),cost=p.cost+3.36;if(cost>=(seen.get(k)??Infinity)||!segment(p.x,p.y,x,y,rx,ry))continue;seen.set(k,cost);parents.set(k,p);nodes.push({x,y,u,v,cost,score:cost+Math.hypot(x-to.x,y-to.y)});}
  }
  if(!goal)return [];const out=[{...to}];for(let p=goal;p&&(p.u||p.v);p=parents.get(key(p.u,p.v)))out.push({x:p.x,y:p.y});return out.reverse();
 }
 window.FarmGround={yard,structures,clear,segment,path,footprint:{cow:[22,8],sheep:[15,6],chicken:[11,4],dog:[11,4]}};
})();
