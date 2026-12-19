/* Repair the farmhouse return, keeping unfinished drafts and local water animations. */
import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import{spawnSync}from'node:child_process';import{fileURLToPath}from'node:url';
const kitRoot=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
export function install(root,{specRoot=kitRoot,failAfterWrites=Infinity}={}){
 const spec=JSON.parse(fs.readFileSync(path.join(specRoot,'updates/gratitude-farm-house-return-v2/patches.json'),'utf8'));
 if(spec.path!=='assets/apps/gratitude-farm/farm.js'||spec.changes.length!==5)throw Error('Unrecognized farmhouse return patch. No files changed.');
 const file=path.join(root,spec.path),before=fs.readFileSync(file),nl=before.includes(Buffer.from('\r\n'))?'\r\n':'\n';let source=before.toString('utf8');
 const base=JSON.parse(fs.readFileSync(path.join(specRoot,'updates/gratitude-farm-flow-v1/patches.json'),'utf8'));
 const changes=source.includes('function returnToSpring(){')?spec.changes:[...base.changes,...spec.changes];
 for(const c of changes){const a=c.before.replace(/\n/g,nl),b=c.after.replace(/\n/g,nl);if(source.split(b).length===2&&!source.replace(b,'').includes(a))continue;if(source.split(a).length!==2||source.includes(b))throw Error('Local farmhouse return code needs reconciliation. No files changed.');source=source.replace(a,b);}
 const after=Buffer.from(source),check=spawnSync(process.execPath,['--input-type=commonjs','--check'],{input:after,encoding:'utf8',windowsHide:true});if(check.status!==0||check.error)throw Error('Patched farm syntax check failed. No files changed.');
 const mf=path.join(root,'assets/manifest.json'),original=fs.readFileSync(mf),manifest=JSON.parse(original.toString('utf8').replace(/^\uFEFF/,''));if(!Array.isArray(manifest.assets))throw Error('Unrecognized manifest. No files changed.');
 const entries=manifest.assets.filter(r=>r.path===spec.path);if(entries.length>1)throw Error('Duplicate farm manifest entry. No files changed.');const record={path:spec.path,bytes:after.length,sha256:crypto.createHash('sha256').update(after).digest('hex'),mime:'text/javascript'};
 if(entries.length)Object.assign(entries[0],record);else manifest.assets.push(record);
 const changed=JSON.stringify(manifest)!==JSON.stringify(JSON.parse(original.toString('utf8').replace(/^\uFEFF/,''))),writes=[];if(!before.equals(after))writes.push({file,before,after});if(changed)writes.push({file:mf,before:original,after:Buffer.from(JSON.stringify(manifest,null,2)+'\n')});
 if(!writes.length)return{changed:0};const parent=path.join(root,'_migration-backups');fs.mkdirSync(parent,{recursive:true});const backup=fs.mkdtempSync(path.join(parent,'gratitude-house-return-'));
 for(const w of writes){const dest=path.join(backup,path.relative(root,w.file));fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,w.before);}
 let n=0;try{for(const w of writes){fs.writeFileSync(w.file,w.after);if(!fs.readFileSync(w.file).equals(w.after))throw Error('Installed farmhouse return verification failed.');if(++n>=failAfterWrites)throw Error('Simulated write failure.');}}catch(e){for(const w of writes)fs.writeFileSync(w.file,w.before);throw Error(e.message+' Original files restored.');}
 return{changed:writes.length,backup};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{console.log(JSON.stringify(install(path.resolve(process.argv[2]||kitRoot))));console.log('Done. Press Ctrl+F5 in the whole Casey page. Click the farmhouse to return to the hot spring. An unfinished draft is retained.');}catch(e){console.error(e.message);process.exitCode=1;}}
