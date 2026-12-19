/* Add note font cycling by patching only recognized Cork Board snippets. */
import fs from 'node:fs';import path from 'node:path';import os from 'node:os';import crypto from 'node:crypto';import {spawnSync}from'node:child_process';import {fileURLToPath}from'node:url';
import {findCasey,verifyRunningCasey}from'./apply-revisions.mjs';
const kitRoot=path.resolve(path.join(path.dirname(fileURLToPath(import.meta.url)),'../..')),hash=b=>crypto.createHash('sha256').update(b).digest('hex');
export function patch(source,changes){for(const c of changes){const nl=source.includes('\r\n')?'\r\n':'\n',a=c.before.replace(/\n/g,nl),b=c.after.replace(/\n/g,nl),count=s=>source.split(s).length-1;if(count(b)===1&&!source.replace(b,'').includes(a))continue;if(count(a)!==1||count(b))throw Error('This local note editor needs reconciliation. No app files changed.');source=source.replace(a,b);}return source;}
export function install(root,{specRoot=kitRoot,fontRoots=[],failAfterWrites=Infinity}={}){
 const spec=JSON.parse(fs.readFileSync(path.join(specRoot,'updates/corkboard-fonts-v1/patches.json'),'utf8')),writes=[];
 const schedule=(file,after)=>{const before=fs.existsSync(file)?fs.readFileSync(file):null;if(!before||!before.equals(after))writes.push({file,before,after});};
 if(spec.files?.length!==2||spec.files.some(f=>!['assets/apps/corkboard.js','assets/apps/corkboard.css'].includes(f.path)))throw Error('Incomplete note-font patch. No app files changed.');
 for(const f of spec.files){const file=path.join(root,f.path);schedule(file,Buffer.from(patch(fs.readFileSync(file,'utf8'),f.changes)));}
 const js=writes.find(w=>w.file.endsWith('.js'));if(js){const check=spawnSync(process.execPath,['--input-type=commonjs','--check'],{input:js.after,encoding:'utf8',windowsHide:true});if(check.status!==0||check.error)throw Error('Note editor syntax check failed. No app files changed.');}
 const mf=path.join(root,'assets/manifest.json'),manifest=JSON.parse(fs.readFileSync(mf,'utf8'));if(!Array.isArray(manifest.assets))throw Error('Unrecognized asset manifest. No app files changed.');
 const roots=[...fontRoots,specRoot,path.join(specRoot,'fonts'),root,path.join(root,'fonts'),path.join(os.homedir(),'Downloads')];
 for(const r of spec.fonts){if(!/^assets\/corkboard\/fonts\/[a-f0-9]{24}\.woff2$/.test(r.path)||path.basename(r.path).slice(0,24)!==r.sha256.slice(0,24))throw Error('Invalid font record. No app files changed.');const file=path.join(root,r.path);let data;
  if(fs.existsSync(file)){data=fs.readFileSync(file);if(hash(data)!==r.sha256)throw Error('An existing hash-named font differs. No app files changed.');}
  else for(const folder of roots){const p=path.join(folder,r.name);if(fs.existsSync(p)){const b=fs.readFileSync(p);if(b.length===r.bytes&&hash(b)===r.sha256){data=b;break;}}}
  if(!data)throw Error('Keep '+r.name+' in fonts beside this command, beside the command itself, or in Downloads. No app files changed.');schedule(file,data);
  const record={path:r.path,sha256:r.sha256,bytes:r.bytes,mime:r.mime},existing=manifest.assets.filter(a=>a.path===r.path);if(existing.length>1||existing.some(a=>a.sha256!==r.sha256||a.bytes!==r.bytes||a.mime!==r.mime))throw Error('Conflicting font manifest entry. No app files changed.');if(!existing.length)manifest.assets.push(record);
 }
 const original=fs.readFileSync(mf);if(JSON.stringify(manifest)!==JSON.stringify(JSON.parse(original)))schedule(mf,Buffer.from(JSON.stringify(manifest,null,2)+'\n'));if(!writes.length)return{root,changed:0};
 const backup=fs.mkdtempSync(path.join(fs.mkdirSync(path.join(root,'_migration-backups'),{recursive:true})||path.join(root,'_migration-backups'),'corkboard-fonts-'));
 for(const w of writes)if(w.before){const p=path.join(backup,path.relative(root,w.file));fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,w.before);}
 let n=0;try{for(const w of writes){fs.mkdirSync(path.dirname(w.file),{recursive:true});fs.writeFileSync(w.file,w.after);if(!fs.readFileSync(w.file).equals(w.after))throw Error('Installed font verification failed.');if(++n>=failAfterWrites)throw Error('Simulated write failure.');}}catch(e){for(const w of writes){if(w.before)fs.writeFileSync(w.file,w.before);else fs.rmSync(w.file,{force:true});}throw Error(e.message+' Original files restored.');}
 return{root,changed:writes.length,backup};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{const root=findCasey(process.argv[2]||kitRoot),result=install(root),active=await verifyRunningCasey(root);console.log(JSON.stringify({...result,runningCasey:active}));console.log('Done. Press Ctrl+F5 in Casey. Double-click a note, then use Aa to change its font.');}catch(e){console.error(e.message);process.exitCode=1;}}
