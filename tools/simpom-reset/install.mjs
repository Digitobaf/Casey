/* Bind the smaller native fast-forward button to the existing timer reset action. */
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
export function install(root,{failAfterWrites=Infinity}={}){
 const payload=path.join(root,'updates/simpom-reset-v1'),config=JSON.parse(fs.readFileSync(path.join(payload,'patches.json'),'utf8')),writes=new Map();
 const allowed=new Set(['assets/apps/simpom/casey-widget.css','assets/apps/simpom/game-panel-controls.js']);
 for(const p of config.patches){if(!allowed.has(p.path))throw Error('Invalid patch path. No app code was changed.');const target=path.join(root,p.path);let text=writes.has(target)?writes.get(target).toString('utf8'):fs.readFileSync(target,'utf8');
  if(p.append){if(text.includes(p.append))continue;if(text.includes('SimPom native reset v1'))throw Error('A different reset button update is already present. No app code was changed.');text+=p.append;}
  else if(text.includes(p.after))continue;else if(text.split(p.before).length===2)text=text.replace(p.before,p.after);else throw Error('Newer control code in '+p.path+' needs reconciliation. No app code was changed.');writes.set(target,Buffer.from(text));
 }
 const changes=[...writes].filter(([p,b])=>!fs.readFileSync(p).equals(b));if(!changes.length){console.log('Done. The SimPom reset button update is already installed.');return;}
 const backup=path.join(root,'_migration-backups','simpom-reset-'+Date.now());const old=new Map();for(const[p]of changes){const b=fs.readFileSync(p);old.set(p,b);const dest=path.join(backup,path.relative(root,p));fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,b);}
 let count=0;try{for(const[p,b]of changes){fs.writeFileSync(p,b);if(++count>=failAfterWrites)throw Error('Simulated copy failure.');}}catch(error){for(const[p,b]of old)fs.writeFileSync(p,b);throw Error(error.message+' Prior app code was restored.');}
 console.log('Done. Reload Casey and reopen SimPom. The smaller fast-forward button now resets the timer.');console.log('The larger fast-forward button still skips music. Previous code is backed up under _migration-backups.');
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{install(path.resolve(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'../..')));}catch(error){console.error(error.message);process.exitCode=1;}}
