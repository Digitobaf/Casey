import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {findCasey} from './fix-monitor.mjs';

const kitRoot=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const htmlTarget='assets/apps/penny-library/The-Penny-Library.html';
const configTarget='assets/apps/penny-library/assets/config.js';
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const count=(text,fragment)=>text.split(fragment).length-1;

export function install(root,{payloadRoot=kitRoot,failAfterWrites=Infinity}={}){
  const specs=path.join(payloadRoot,'updates/penny-library-cosmetic-v1');
  const cosmetic=JSON.parse(fs.readFileSync(path.join(specs,'changes.json'),'utf8'));
  const audio=JSON.parse(fs.readFileSync(path.join(specs,'audio-changes.json'),'utf8'));
  if(cosmetic.version!==1||cosmetic.target!==htmlTarget||cosmetic.changes?.length!==6||audio.version!==1||audio.target!==configTarget||audio.assets?.length!==5)throw Error('Incomplete update. No files changed.');
  const writes=[];
  function queue(target,after){
    const file=path.join(root,target),before=fs.existsSync(file)?fs.readFileSync(file):null;
    if(!before||!before.equals(after))writes.push({file,before,after});
  }
  const htmlBefore=fs.readFileSync(path.join(root,htmlTarget));let html=htmlBefore.toString('utf8');
  if(!html.includes('The Penny Library')||!html.includes('id="booth-opening"'))throw Error('Unrecognized Penny Library page. No files changed.');
  for(const change of cosmetic.changes){
    if(typeof change.before!=='string'||!change.before||typeof change.after!=='string')throw Error('Invalid cosmetic patch.');
    if(change.after&&count(html,change.after)===1)continue;
    if(change.after&&count(html,change.after)>1)throw Error('Duplicate cosmetic patch fragments. No files changed.');
    const candidates=[change.before,...(change.alternates||[])].filter(fragment=>count(html,fragment)>0);
    if(candidates.length===1&&count(html,candidates[0])===1)html=html.replace(candidates[0],change.after);
    else if(candidates.length||(change.after&&count(html,change.after)!==1))throw Error('Monitor cutout differs from the supplied version. No files changed.');
  }
  const configBefore=fs.readFileSync(path.join(root,configTarget));let config=configBefore.toString('utf8');
  const eol=config.includes('\r\n')?'\r\n':'\n',oldArray=audio.before.replace(/\r?\n/g,eol),newArray=audio.after.replace(/\r?\n/g,eol);
  if(count(config,oldArray)===1)config=config.replace(oldArray,newArray);
  else if(count(config,newArray)!==1)throw Error('Checked-out sound list differs from the supplied version. No files changed.');
  const htmlAfter=Buffer.from(html),configAfter=Buffer.from(config);
  queue(htmlTarget,htmlAfter);queue(configTarget,configAfter);
  const seen=new Set();
  for(const record of audio.assets){
    if(!/^assets\/apps\/penny-library\/assets\/sounds\/checked-out-revised\/[a-f0-9]{24}\.mp3$/.test(record.path)||seen.has(record.path))throw Error('Invalid revised audio record.');
    seen.add(record.path);
    const bytes=fs.readFileSync(path.join(payloadRoot,record.path));
    if(bytes.length!==record.bytes||sha(bytes)!==record.sha256)throw Error('Revised audio verification failed. No files changed.');
    const current=path.join(root,record.path);
    if(fs.existsSync(current)&&!fs.readFileSync(current).equals(bytes))throw Error('Conflicting audio file. No files changed.');
    queue(record.path,bytes);
  }
  const manifestTarget='assets/manifest.json',manifestFile=path.join(root,manifestTarget);
  if(fs.existsSync(manifestFile)){
    const raw=fs.readFileSync(manifestFile,'utf8'),bom=raw.startsWith('\uFEFF')?'\uFEFF':'',manifest=JSON.parse(raw.replace(/^\uFEFF/,''));
    if(!Array.isArray(manifest.assets))throw Error('Unrecognized manifest. No files changed.');
    let changed=false;
    for(const record of [{path:htmlTarget,sha256:sha(htmlAfter),bytes:htmlAfter.length},{path:configTarget,sha256:sha(configAfter),bytes:configAfter.length},...audio.assets]){
      const matches=manifest.assets.filter(x=>x.path===record.path);
      if(matches.length>1)throw Error('Duplicate update manifest record. No files changed.');
      const entry=matches[0];
      if(entry){if(entry.sha256!==record.sha256||entry.bytes!==record.bytes){Object.assign(entry,{sha256:record.sha256,bytes:record.bytes});changed=true;}}
      else if(seen.has(record.path)){const {sourceName,...publicRecord}=record;manifest.assets.push(publicRecord);changed=true;}
    }
    if(changed)queue(manifestTarget,Buffer.from(bom+JSON.stringify(manifest,null,2)+'\n'));
  }
  const applied=[];
  try{
    for(const item of writes){
      fs.mkdirSync(path.dirname(item.file),{recursive:true});applied.push(item);
      fs.writeFileSync(item.file,item.after);
      if(!fs.readFileSync(item.file).equals(item.after))throw Error('Write verification failed.');
      if(applied.length>=failAfterWrites)throw Error('Simulated write failure.');
    }
  }catch(error){
    for(const item of applied.reverse()){if(item.before)fs.writeFileSync(item.file,item.before);else fs.rmSync(item.file,{force:true});}
    throw Error(error.message+' Previous files restored.');
  }
  return{root,changed:writes.length,htmlSha256:sha(htmlAfter),configSha256:sha(configAfter),checkedOutClips:audio.assets.length};
}

if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  try{
    const result=install(findCasey(process.argv[2]||kitRoot));console.log(JSON.stringify(result));
    for(const [target,expected]of [[htmlTarget,result.htmlSha256],[configTarget,result.configSha256]]){
      let active;
      try{const reply=await fetch('http://127.0.0.1:43187/'+target+'?penny-update-check='+Date.now(),{signal:AbortSignal.timeout(2000)});if(reply.ok)active=sha(Buffer.from(await reply.arrayBuffer()));}catch{}
      if(active&&active!==expected)throw Error('The running Casey serves a different folder. This update changed '+result.root+'. Run this update in the folder used by your current launcher.');
    }
    console.log('Done. Press Ctrl+F5 on the whole Casey page. Monitor/sill cosmetics and checked-out sounds updated. Resizing, dragging, gameplay and saved data are untouched.');
  }catch(error){console.error(error.message);process.exitCode=1;}
}
