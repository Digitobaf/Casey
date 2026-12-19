/* Patch only Cork Board pointer capture, native editing and immediate clearing. */
import fs from 'node:fs';import path from 'node:path';import {spawnSync}from'node:child_process';import {fileURLToPath}from'node:url';
const changes=[
 ["try{root.setPointerCapture(e.pointerId);}catch{}}\nitems.addEventListener('pointerdown'","drag.capture=spawn?root:n;try{drag.capture.setPointerCapture(e.pointerId);}catch{}}\nitems.addEventListener('pointerdown'"],
 ['try{root.releasePointerCapture(e.pointerId);}catch{}if(cancel)','try{d.capture.releasePointerCapture(e.pointerId);}catch{}if(cancel)'],
 ["items.addEventListener('dblclick',e=>{const n=e.target.closest('.cb-item');if(!n||busy)return;","items.addEventListener('dblclick',e=>{const n=e.target.closest('.cb-item');if(!n||busy||e.target.closest('textarea,.cb-handle'))return;"],
 ['function confirmClear(){if(!busy&&state.items.length){shade.hidden=false;cancelClear.focus();}}','function confirmClear(){if(!busy&&state.items.length)clearBoard();}']
];
export function patch(source){for(const[before,after]of changes){if(source.split(after).length===2&&!source.includes(before))continue;if(source.split(before).length!==2||source.includes(after))throw Error('This local Cork Board code needs reconciliation. No files changed.');source=source.replace(before,after);}return source;}
export function fix(root,{failAfterWrite=false}={}){
 const file=path.join(root,'assets/apps/corkboard.js'),before=fs.readFileSync(file),after=Buffer.from(patch(before.toString('utf8')));if(before.equals(after)){console.log('Done. Cork Board note editing and immediate clearing are already fixed.');return;}
 const check=spawnSync(process.execPath,['--input-type=commonjs','--check'],{input:after,encoding:'utf8',windowsHide:true});if(check.status!==0||check.error)throw Error('Cork Board failed its syntax check. No files changed.');
 const parent=path.join(root,'_migration-backups');fs.mkdirSync(parent,{recursive:true});const backup=fs.mkdtempSync(path.join(parent,'corkboard-notes-'));fs.writeFileSync(path.join(backup,'corkboard.js'),before);
 try{fs.writeFileSync(file,after);if(failAfterWrite)throw Error('Simulated write failure.');}catch(e){fs.writeFileSync(file,before);throw Error(e.message+' Original file was restored.');}
 console.log('Done. Reload Casey. Double-click a placed Post-it to edit. The egg man and Clear Board now clear immediately.');console.log('Previous file: '+backup);
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{fix(path.resolve(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'../..')));}catch(e){console.error(e.message);process.exitCode=1;}}
