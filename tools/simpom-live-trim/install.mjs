/* Append only the integrated SimPom Live Mode trim override. */
import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {fileURLToPath}from'node:url';
export const rule='\n/* SimPom live trim fix v1: Live Mode keeps the clean UniversalBack teal edge. */\n#sims-pomodoro-preview[data-mode="live"] .sp-panel::after{display:none}\n';
const target='assets/apps/simpom/casey-widget.css';
export function findCasey(start,{home=os.homedir()}={}){const valid=root=>[target,'assets/apps/simpom/SimPom.html','assets/apps/simpom/style.css'].every(n=>fs.existsSync(path.join(root,n)));let root=path.resolve(start);for(let i=0;i<10;i++){if(valid(root))return root;const parent=path.dirname(root);if(parent===root)break;root=parent;}root=path.join(home,'Documents',"Casey's Room");if(valid(root))return root;throw Error('Put this extracted kit inside the existing Casey folder, then run it again. No app files changed.');}
export function install(root,{failAfterWrite=false}={}){
 const file=path.join(root,target),before=fs.readFileSync(file),text=before.toString('utf8'),newline=text.includes('\r\n')?'\r\n':'\n',append=rule.replace(/\n/g,newline);
 if(text.includes(append)){console.log('Done. The Live Mode trim fix is already installed. Press Ctrl+F5 in Casey.');return{changed:0};}
 if(text.includes('SimPom live trim fix v1')||!text.includes('The approved native UI, hosted as a transparent Casey desktop widget.')||!fs.readFileSync(path.join(root,'assets/apps/simpom/style.css'),'utf8').includes('.sp-panel::after'))throw Error('This local SimPom stylesheet needs reconciliation. No app files changed.');
 const after=Buffer.concat([before,Buffer.from(append)]),parent=path.join(root,'_migration-backups');fs.mkdirSync(parent,{recursive:true});const backup=fs.mkdtempSync(path.join(parent,'simpom-live-trim-'));fs.writeFileSync(path.join(backup,'casey-widget.css'),before);
 try{fs.writeFileSync(file,after);if(failAfterWrite)throw Error('Simulated write failure.');if(!fs.readFileSync(file).equals(after))throw Error('Installed stylesheet verification failed.');}catch(e){fs.writeFileSync(file,before);throw Error(e.message+' Original stylesheet was restored.');}
 console.log('Done. Press Ctrl+F5 in the whole Casey page, then reopen SimPom.');console.log('Only the Live Mode trim is hidden. Buy and Build Mode artwork is retained.');console.log('Casey folder: '+root);console.log('Previous stylesheet: '+backup);return{changed:1,backup};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{install(findCasey(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'../..')));}catch(e){console.error(e.message);process.exitCode=1;}}
