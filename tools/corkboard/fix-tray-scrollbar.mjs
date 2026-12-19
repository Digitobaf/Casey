/* Selectively repair the tray renderer and remove the house's visual highlight. */
import fs from 'node:fs';import path from 'node:path';import {spawnSync}from'node:child_process';import {fileURLToPath}from'node:url';
import {findCasey,verifyRunningCasey}from'./apply-revisions.mjs';
const kitRoot=path.resolve(path.join(path.dirname(fileURLToPath(import.meta.url)),'../..'));
export function patch(source,changes){
 for(const change of changes){
  const newline=source.includes('\r\n')?'\r\n':'\n',before=change.before.replace(/\n/g,newline),after=change.after.replace(/\n/g,newline);
  const count=s=>source.split(s).length-1;
  if(count(after)===1&&!source.replace(after,'').includes(before))continue;
  if(count(before)!==1||count(after))throw Error('The local tray renderer needs reconciliation. No app files changed.');
  source=source.replace(before,after);
 }
 return source;
}
export function fix(root,{specRoot=kitRoot,failAfterWrites=Infinity}={}){
 const spec=JSON.parse(fs.readFileSync(path.join(specRoot,'updates/corkboard-tray-fix-v1/patches.json'),'utf8'));
 if(spec.files?.length!==2||new Set(spec.files.map(f=>f.path)).size!==2||spec.files.some(f=>!['assets/apps/corkboard.js','assets/apps/corkboard.css'].includes(f.path)))throw Error('Incomplete tray fix. No app files changed.');
 const writes=spec.files.map(f=>{const file=path.join(root,f.path),before=fs.readFileSync(file),after=Buffer.from(patch(before.toString('utf8'),f.changes));return{file,before,after};}).filter(w=>!w.before.equals(w.after));
 const js=writes.find(w=>w.file.endsWith('.js'));
 if(js){const check=spawnSync(process.execPath,['--input-type=commonjs','--check'],{input:js.after,encoding:'utf8',windowsHide:true});if(check.status!==0||check.error)throw Error('Cork Board failed its syntax check. No app files changed.');}
 if(!writes.length)return{root,changed:0};
 const parent=path.join(root,'_migration-backups');fs.mkdirSync(parent,{recursive:true});const backup=fs.mkdtempSync(path.join(parent,'corkboard-tray-'));
 for(const w of writes){const file=path.join(backup,path.relative(root,w.file));fs.mkdirSync(path.dirname(file),{recursive:true});fs.writeFileSync(file,w.before);}
 let count=0;try{for(const w of writes){fs.writeFileSync(w.file,w.after);if(!fs.readFileSync(w.file).equals(w.after))throw Error('Installed file verification failed.');if(++count>=failAfterWrites)throw Error('Simulated write failure.');}}catch(e){for(const w of writes)fs.writeFileSync(w.file,w.before);throw Error(e.message+' Original files were restored.');}
 return{root,changed:writes.length,backup};
}
async function main(){const reportFile=path.join(kitRoot,'Cork Board Tray Fix Result.txt');try{const root=findCasey(process.argv[2]||kitRoot),result=fix(root),active=await verifyRunningCasey(root),lines=['Casey folder: '+root,'Changed app files: '+result.changed,'Running Casey: '+active.status];if(result.backup)lines.push('Previous files: '+result.backup);if(active.status==='mismatch'){lines.push('The running server is serving different files: '+active.mismatches.join(', '),'Run this fix from the folder used by your current Start AIM launcher.');process.exitCode=2;}else lines.push('Done. Press Ctrl+F5 in the whole Casey browser page to load the tray and house fix.');fs.writeFileSync(reportFile,lines.join('\n')+'\n');console.log(lines.join('\n'));}catch(e){fs.writeFileSync(reportFile,e.message+'\n');console.error(e.message);process.exitCode=1;}}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))await main();
