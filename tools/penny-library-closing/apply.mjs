import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
const kitRoot=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const target='assets/apps/penny-library/assets/config.js';
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
export function findCasey(start){for(let p=path.resolve(start),i=0;i<6;i++){if(fs.existsSync(path.join(p,target)))return p;const up=path.dirname(p);if(up===p)break;p=up;}const usual=path.join(os.homedir(),'Documents',"Casey's Room");if(fs.existsSync(path.join(usual,target)))return usual;throw Error("Extract into your existing Casey's Room folder. No files changed.");}
export function install(root,{payloadRoot=kitRoot,failAfterWrites=Infinity,dryRun=false}={}){
 const spec=JSON.parse(fs.readFileSync(path.join(payloadRoot,'updates/penny-library-more-closing/manifest.json'),'utf8'));
 if(spec.version!==2||spec.target!==target||spec.assets?.length!==5)throw Error('Incomplete closing audio update. No files changed.');
 const file=path.join(root,target),before=fs.readFileSync(file),text=before.toString('utf8');
 const matches=[...text.matchAll(/"closing"\s*:\s*\{[^{}]*?"variants"\s*:\s*(\[[\s\S]*?\])/g)];
 if(matches.length!==1)throw Error('Unrecognized closing sound configuration. No files changed.');
 const match=matches[0],array=match[1],existing=JSON.parse(array);
 if(!Array.isArray(existing)||!existing.length||existing.some(x=>typeof x!=='string'||!x))throw Error('Invalid closing variant list. No files changed.');
 const newest=spec.assets.map(r=>r.path.replace('assets/apps/penny-library/',''));
 const add=newest.filter(p=>!existing.includes(p)),older=existing.filter(p=>!newest.includes(p)),ordered=[];
 for(let i=0;i<Math.max(newest.length,older.length);i++){if(i<newest.length)ordered.push(newest[i]);if(i<older.length)ordered.push(older[i]);}
 const eol=text.includes('\r\n')?'\r\n':'\n';
 const updated=JSON.stringify(ordered)===JSON.stringify(existing)?array:'['+eol+ordered.map(p=>'          '+JSON.stringify(p)).join(','+eol)+eol+'        ]';
 const start=match.index+match[0].length-array.length,after=Buffer.from(text.slice(0,start)+updated+text.slice(start+array.length));
 const writes=[];
 function queue(relative,bytes){const f=path.join(root,relative),old=fs.existsSync(f)?fs.readFileSync(f):null;if(!old||!old.equals(bytes))writes.push({file:f,before:old,after:bytes});}
 queue(target,after);const seen=new Set();
 for(const record of spec.assets){
  if(!/^assets\/apps\/penny-library\/assets\/sounds\/closing-more\/[a-f0-9]{24}\.mp3$/.test(record.path)||seen.has(record.path))throw Error('Invalid closing audio record. No files changed.');seen.add(record.path);
  const bytes=fs.readFileSync(path.join(payloadRoot,record.path));if(bytes.length!==record.bytes||sha(bytes)!==record.sha256)throw Error('Closing recording checksum failed. No files changed.');
  const current=path.join(root,record.path);if(fs.existsSync(current)&&!fs.readFileSync(current).equals(bytes))throw Error('Conflicting closing recording. No files changed.');queue(record.path,bytes);
 }
 const manifestPath='assets/manifest.json',mf=path.join(root,manifestPath);
 if(fs.existsSync(mf)){
  const raw=fs.readFileSync(mf,'utf8'),bom=raw.startsWith('\uFEFF')?'\uFEFF':'',manifest=JSON.parse(raw.replace(/^\uFEFF/,''));if(!Array.isArray(manifest.assets))throw Error('Unrecognized manifest. No files changed.');let changed=false;
  for(const r of [{path:target,bytes:after.length,sha256:sha(after)},...spec.assets]){
   const entries=manifest.assets.filter(x=>x.path===r.path);if(entries.length>1)throw Error('Duplicate manifest entry. No files changed.');
   if(entries.length){if(entries[0].sha256!==r.sha256||entries[0].bytes!==r.bytes){Object.assign(entries[0],{sha256:r.sha256,bytes:r.bytes});changed=true;}}
   else if(seen.has(r.path)){const {sourceName,...record}=r;manifest.assets.push(record);changed=true;}
  }
  if(changed)queue(manifestPath,Buffer.from(bom+JSON.stringify(manifest,null,2)+'\n'));
 }
 if(dryRun)return{root,changed:writes.length,added:add.length,closingVariants:ordered.length,configSha256:sha(after),writes};
 const applied=[];try{for(const w of writes){fs.mkdirSync(path.dirname(w.file),{recursive:true});applied.push(w);fs.writeFileSync(w.file,w.after);if(!fs.readFileSync(w.file).equals(w.after))throw Error('Write verification failed.');if(applied.length>=failAfterWrites)throw Error('Simulated write failure.');}}
 catch(error){for(const w of applied.reverse()){if(w.before)fs.writeFileSync(w.file,w.before);else fs.rmSync(w.file,{force:true});}throw Error(error.message+' Previous files restored.');}
 return{root,changed:writes.length,added:add.length,closingVariants:ordered.length,configSha256:sha(after)};
}
export async function verifyServed(root,{baseUrl='http://127.0.0.1:43187/',payloadRoot=kitRoot}={}){
 const url=new URL(target,baseUrl);url.searchParams.set('closing-update-check',Date.now());
 let response;try{response=await fetch(url,{signal:AbortSignal.timeout(2000)});}catch{return{serverReachable:false};}
 if(!response.ok)throw Error('Casey did not serve the current config (HTTP '+response.status+'). Updated folder: '+root);
 if(sha(Buffer.from(await response.arrayBuffer()))!==sha(fs.readFileSync(path.join(root,target))))throw Error('The running Casey serves a different folder. Run this update in the folder used by your existing launcher. Updated folder: '+root);
 const spec=JSON.parse(fs.readFileSync(path.join(payloadRoot,'updates/penny-library-more-closing/manifest.json'),'utf8'));
 for(const record of spec.assets){
  const reply=await fetch(new URL(record.path,baseUrl),{signal:AbortSignal.timeout(5000)});
  if(!reply.ok||sha(Buffer.from(await reply.arrayBuffer()))!==record.sha256)throw Error('Casey could not serve the new ending '+record.sourceName+'. Restart the existing Casey launcher and run this update again.');
 }
 return{serverReachable:true,newRecordingsServed:spec.assets.length};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 try{const result=install(findCasey(process.argv[2]||kitRoot));console.log(JSON.stringify(result));const served=await verifyServed(result.root);console.log(JSON.stringify(served));
 if(!served.serverReachable)console.log('The Casey server was not reachable for the playback-file check. Start Casey with your existing launcher, then run this update again to verify it.');
 console.log('Done. New and original final endings now alternate. Press Ctrl+F5 on the whole Casey page, then reopen Penny Library. A new final line is selected within two completed days.');
 }catch(error){console.error(error.message);process.exitCode=1;}
}
