/* Selective Automaton-only code update; no media or other app replacements. */
import fs from 'node:fs';import path from 'node:path';import {spawnSync} from 'node:child_process';import {fileURLToPath} from 'node:url';import {patchJS,patchCSS} from './patch.mjs';
export function install(root,{failAfterWrites=Infinity}={}){
 const writes=new Map();
 for(const[name,patch]of[['automaton.js',patchJS],['automaton.css',patchCSS]]){const p=path.join(root,'assets/apps',name),before=fs.readFileSync(p,'utf8'),after=patch(before);if(before!==after)writes.set(p,Buffer.from(after));if(name.endsWith('.js')){const check=spawnSync(process.execPath,['--input-type=commonjs','--check'],{input:after,encoding:'utf8',windowsHide:true});if(check.error||check.status!==0)throw Error('The patched Automaton failed its syntax check. No files changed.');}}
 if(!writes.size){console.log('Done. The foreground base and stronger magic are already installed.');return;}
 const parent=path.join(root,'_migration-backups');fs.mkdirSync(parent,{recursive:true});const backup=fs.mkdtempSync(path.join(parent,'automaton-effects-')),old=new Map();
 for(const[p]of writes){const b=fs.readFileSync(p);old.set(p,b);const dest=path.join(backup,path.relative(root,p));fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,b);}
 let count=0;try{for(const[p,b]of writes){fs.writeFileSync(p,b);if(++count>=failAfterWrites)throw Error('Simulated write failure.');}}
 catch(error){for(const[p,b]of old)fs.writeFileSync(p,b);throw Error(error.message+' Original files were restored.');}
 console.log('Done. Reload Casey and reopen Automaton. The gold lip now cradles the glass, with stronger smoke and sparkles inside.');console.log('Previous files: '+backup);
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{install(path.resolve(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'../..')));}catch(error){console.error(error.message);process.exitCode=1;}}
