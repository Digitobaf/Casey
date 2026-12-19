/* Porcina-only data update: retain every other installed object and helper. */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {isDeepStrictEqual as equal} from 'node:util';
import {fileURLToPath} from 'node:url';
const id='42c078b3', hash=b=>crypto.createHash('sha256').update(b).digest('hex');
function span(text,kind){
 const re=kind==='objects'?/"id"\s*:\s*"42c078b3"/g:/"42c078b3"\s*:/g,matches=[...text.matchAll(re)];
 if(matches.length!==1)throw Error('Cannot identify the installed Porcina entry. No files changed.');
 const m=matches[0],start=kind==='objects'?text.lastIndexOf('{',m.index):text.indexOf('{',m.index+m[0].length);
 let depth=0,string=false,escape=false;
 for(let i=start;i<text.length;i++){
  const c=text[i];if(string){if(escape)escape=false;else if(c==='\\')escape=true;else if(c==='"')string=false;continue;}
  if(c==='"')string=true;else if(c==='{')depth++;else if(c==='}'&&!--depth)return[start,i+1];
 }
 throw Error('Incomplete Porcina entry. No files changed.');
}
export function patchSource(text,kind,config){
 const [start,end]=span(text,kind),entry=JSON.parse(text.slice(start,end));
 if(kind==='objects'){
  if(entry.id!==id||!equal(entry.sprites,config.sprites)||!equal(entry.canvas,config.canvas)||!entry.sounds?.fridge_c_running?.clips?.length)throw Error('Installed Porcina artwork differs; its food needs reconciliation. No files changed.');
  entry.layers=config.layers;entry.sounds.fridge_c_running.loop=true;
 }else{
  if(!equal(entry.click?.steps?.map(s=>s.state),[1,2,3,4,5,4,3,2,1,0])||entry.active?.sound?.event!=='fridge_c_running')throw Error('Installed Porcina animation differs; no files changed.');
  for(const s of entry.click.steps)s.layers=s.state?[0,s.state]:[];
  entry.active.sound.loop=true;entry.click.preserveAmbient=true;
  entry.note='Original food layers follow door steps 1–5; native door pixels occlude interior food. The running fridge drone loops throughout the timer and door animation.';
 }
 const original=JSON.parse(text.slice(start,end));return equal(original,entry)?text:text.slice(0,start)+JSON.stringify(entry)+text.slice(end);
}
export function install(root,{failAfterWrites=Infinity}={}){
 const payload=path.join(root,'updates/simpom-porcina-v1'),config=JSON.parse(fs.readFileSync(path.join(payload,'patch.json'),'utf8')),writes=new Map();
 for(const kind of ['objects','behaviors']){
  const target=path.join(root,'assets/apps/simpom/'+kind+'.js'),before=fs.readFileSync(target,'utf8');writes.set(target,Buffer.from(patchSource(before,kind,config)));
 }
 const manifestPath=path.join(root,'assets/manifest.json'),manifest=JSON.parse(fs.readFileSync(manifestPath,'utf8'));if(!Array.isArray(manifest.assets))throw Error('Unrecognized media manifest. No files changed.');
 for(const asset of config.media){
  if(!/^assets\/apps\/simpom\/assets\/images\/[a-f0-9]{24}\.png$/.test(asset.path))throw Error('Invalid media path. No files changed.');
  const bytes=fs.readFileSync(path.join(payload,asset.path));if(hash(bytes)!==asset.sha256||bytes.length!==asset.bytes)throw Error('Incomplete update download. No files changed.');
  const target=path.join(root,asset.path);if(fs.existsSync(target)){if(hash(fs.readFileSync(target))!==asset.sha256)throw Error('Existing hash-named media differs. No files changed.');}else writes.set(target,bytes);
  const entries=manifest.assets.filter(a=>a.path===asset.path);if(entries.length>1||entries.some(a=>a.sha256!==asset.sha256||a.bytes!==asset.bytes))throw Error('Conflicting media manifest entry. No files changed.');
  if(!entries.length)manifest.assets.push(asset);
 }
 const manifestBefore=JSON.parse(fs.readFileSync(manifestPath,'utf8'));if(!equal(manifest,manifestBefore))writes.set(manifestPath,Buffer.from(JSON.stringify(manifest,null,2)+'\n'));
 const changes=[...writes].filter(([p,b])=>!fs.existsSync(p)||!fs.readFileSync(p).equals(b));if(!changes.length){console.log('Done. Porcina food and looping drone are already installed.');return;}
 const backup=path.join(root,'_migration-backups','simpom-porcina-'+Date.now()),old=new Map();
 for(const[p]of changes){const b=fs.existsSync(p)?fs.readFileSync(p):null;old.set(p,b);if(b){const dest=path.join(backup,path.relative(root,p));fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,b);}}
 let count=0;try{for(const[p,b]of changes){fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,b);if(++count>=failAfterWrites)throw Error('Simulated write failure.');}}
 catch(error){for(const[p,b]of old)if(b)fs.writeFileSync(p,b);else fs.rmSync(p,{force:true});throw Error(error.message+' Original files were restored.');}
 console.log('Done. Reload Casey and reopen SimPom. Porcina now has food and a looping fridge drone.');console.log('Only Porcina data and its media were updated. Previous files: '+backup);
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 try{install(path.resolve(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'../..')));}catch(error){console.error(error.message);process.exitCode=1;}
}
