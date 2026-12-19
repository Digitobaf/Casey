/* Targeted SimPom audio update; preserve installed HTML, apps and private data. */
import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import {spawnSync} from 'node:child_process';import {fileURLToPath} from 'node:url';import {patchCode,patchWall} from './patch.mjs';
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
export function install(root,{failAfterWrites=Infinity}={}){
 const payload=path.join(root,'updates/simpom-background-audio-v1'),config=JSON.parse(fs.readFileSync(path.join(payload,'update.json'),'utf8')),patches=JSON.parse(fs.readFileSync(path.join(payload,'code-patches.json'),'utf8')),writes=new Map();
 for(const name of['player.js','catalog-music.js','objects.js','behaviors.js']){
  const p=path.join(root,'assets/apps/simpom',name),before=fs.readFileSync(p,'utf8'),after=name==='objects.js'||name==='behaviors.js'?patchWall(before,name.slice(0,-3),config):patchCode(before,patches[name]);
  const check=spawnSync(process.execPath,['--input-type=commonjs','--check'],{input:after,encoding:'utf8',windowsHide:true});if(check.error||check.status!==0)throw Error('The patched SimPom code failed its syntax check. No files changed.');writes.set(p,Buffer.from(after));
 }
 const manifestPath=path.join(root,'assets/manifest.json'),manifestBefore=fs.readFileSync(manifestPath,'utf8'),manifest=JSON.parse(manifestBefore);if(!Array.isArray(manifest.assets))throw Error('Unrecognized media manifest. No files changed.');
 if(config.media?.length!==1)throw Error('Incomplete update media list. No files changed.');
 for(const asset of config.media){
  if(!/^assets\/apps\/simpom\/assets\/audio\/[a-f0-9]{24}\.mp3$/.test(asset.path))throw Error('Invalid media path. No files changed.');const b=fs.readFileSync(path.join(payload,asset.path));if(hash(b)!==asset.sha256||b.length!==asset.bytes)throw Error('Incomplete update download. No files changed.');const p=path.join(root,asset.path);
  if(fs.existsSync(p)){if(!fs.readFileSync(p).equals(b))throw Error('Existing hash-named media differs. No files changed.');}else writes.set(p,b);
  const entries=manifest.assets.filter(a=>a.path===asset.path);if(entries.length>1||entries.some(a=>a.sha256!==asset.sha256||a.bytes!==asset.bytes))throw Error('Conflicting media manifest record. No files changed.');if(!entries.length)manifest.assets.push(asset);
 }
 if(JSON.stringify(manifest)!==JSON.stringify(JSON.parse(manifestBefore)))writes.set(manifestPath,Buffer.from(JSON.stringify(manifest,null,2)+'\n'));
 const changes=[...writes].filter(([p,b])=>!fs.existsSync(p)||!fs.readFileSync(p).equals(b));if(!changes.length){console.log('Done. SimPom background audio and wall bubbles are already installed.');return;}
 const parent=path.join(root,'_migration-backups');fs.mkdirSync(parent,{recursive:true});const backup=fs.mkdtempSync(path.join(parent,'simpom-background-audio-')),old=new Map();
 for(const[p]of changes){const b=fs.existsSync(p)?fs.readFileSync(p):null;old.set(p,b);if(b){const dest=path.join(backup,path.relative(root,p));fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,b);}}
 let count=0;try{for(const[p,b]of changes){fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,b);if(++count>=failAfterWrites)throw Error('Simulated write failure.');}}catch(error){for(const[p,b]of old)if(b)fs.writeFileSync(p,b);else fs.rmSync(p,{force:true});throw Error(error.message+' Original files were restored.');}
 console.log('Done. Reload Casey and reopen SimPom. Audio continues while minimized or in another tab; Strangled Ebullience has a looping bubbles sound.');console.log('Previous files: '+backup);
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{install(path.resolve(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'../..')));}catch(error){console.error(error.message);process.exitCode=1;}}
