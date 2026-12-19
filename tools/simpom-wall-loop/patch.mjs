import {isDeepStrictEqual as equal} from 'node:util';
function span(text,kind,id){
 const pattern=kind==='objects'?new RegExp('"id"\\s*:\\s*"'+id+'"','g'):new RegExp('"'+id+'"\\s*:','g'),matches=[...text.matchAll(pattern)];if(matches.length!==1)throw Error('Cannot identify the Strangled Ebullience wall. No files changed.');
 const m=matches[0],start=kind==='objects'?text.lastIndexOf('{',m.index):text.indexOf('{',m.index+m[0].length);let depth=0,string=false,escape=false;
 for(let i=start;i<text.length;i++){const c=text[i];if(string){if(escape)escape=false;else if(c==='\\')escape=true;else if(c==='"')string=false;continue;}if(c==='"')string=true;else if(c==='{')depth++;else if(c==='}'&&!--depth)return[start,i+1];}throw Error('Incomplete wall entry. No files changed.');
}
export function patchWall(text,config){
 const[start,end]=span(text,'objects',config.id),entry=JSON.parse(text.slice(start,end)),sound=entry.sounds?.[config.event];
 if(equal(sound,config.sound))return text;
 if(entry.id!==config.id||!entry.name?.includes('Ebullience')||!equal(sound,config.previousSound))throw Error('The installed wall loop needs reconciliation. No files changed.');
 entry.sounds[config.event]=config.sound;return text.slice(0,start)+JSON.stringify(entry)+text.slice(end);
}
