import {isDeepStrictEqual as equal} from 'node:util';
export function patchCode(text,patches){let out=text;for(const[a,b]of patches){if(out.includes(b))continue;if(out.split(a).length!==2)throw Error('The installed SimPom code needs reconciliation. No files changed.');out=out.replace(a,b);}return out;}
function span(text,kind,id){
 const pattern=kind==='objects'?new RegExp('"id"\\s*:\\s*"'+id+'"','g'):new RegExp('"'+id+'"\\s*:','g'),matches=[...text.matchAll(pattern)];if(matches.length!==1)throw Error('Cannot identify the Strangled Ebullience wall. No files changed.');
 const m=matches[0],start=kind==='objects'?text.lastIndexOf('{',m.index):text.indexOf('{',m.index+m[0].length);let depth=0,string=false,escape=false;
 for(let i=start;i<text.length;i++){const c=text[i];if(string){if(escape)escape=false;else if(c==='\\')escape=true;else if(c==='"')string=false;continue;}if(c==='"')string=true;else if(c==='{')depth++;else if(c==='}'&&!--depth)return[start,i+1];}throw Error('Incomplete wall entry. No files changed.');
}
export function patchWall(text,kind,config){
 const[start,end]=span(text,kind,config.id),original=JSON.parse(text.slice(start,end)),entry=structuredClone(original);
 if(kind==='objects'){
  if(entry.id!==config.id||!entry.name.includes('Ebullience')||!entry.sounds)throw Error('The installed wall differs. No files changed.');
  if(entry.sounds[config.event]&&!equal(entry.sounds[config.event],config.sound))throw Error('A different wall bubbles sound exists. No files changed.');entry.sounds[config.event]=config.sound;
 }else{
  if(!equal(entry.active?.steps?.map(s=>s.state),[0,1,2,3,4])||entry.active?.loop!==true)throw Error('The wall animation needs reconciliation. No files changed.');
  const sound={event:config.event,loop:true};if(entry.active.sound&&!equal(entry.active.sound,sound))throw Error('The wall already has a different ambient sound. No files changed.');entry.active.sound=sound;
  if(entry.note==='Five water-wall bubble frames; generic kinetic sculpture sound omitted.')entry.note='Five water-wall bubble frames with the supplied looping bubbles sound while the timer runs.';
 }
 return equal(original,entry)?text:text.slice(0,start)+JSON.stringify(entry)+text.slice(end);
}
