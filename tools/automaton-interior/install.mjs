/* Targeted cloth/centered AI glass update; includes the earlier display/coin fixes. */
import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import {spawnSync} from 'node:child_process';import {fileURLToPath} from 'node:url';import {patchJS,patchCSS} from './patch.mjs';
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
export function install(root,{failAfterWrites=Infinity}={}){
 const payload=path.join(root,'updates/automaton-interior-v1'),config=JSON.parse(fs.readFileSync(path.join(payload,'update.json'),'utf8')),jsPath=path.join(root,'assets/apps/automaton.js'),cssPath=path.join(root,'assets/apps/automaton.css'),beforeJS=fs.readFileSync(jsPath,'utf8'),beforeCSS=fs.readFileSync(cssPath,'utf8');
 const js=patchJS(beforeJS,config),css=patchCSS(beforeCSS),syntax=spawnSync(process.execPath,['--input-type=commonjs','--check'],{input:js,encoding:'utf8',windowsHide:true});if(syntax.error||syntax.status!==0)throw Error('The patched Automaton failed its syntax check. No files changed.');
 const metadata=JSON.parse(js.match(/^const MEDIA=(\{[^\r\n]+\});$/m)[1]);
 for(const name of ['tent','poster','head_atlas','coin_atlas']){const n=metadata[name];if(!/^\/assets\/images\/[a-f0-9]{24}\.png$/.test(n))throw Error('Invalid existing artwork reference. No files changed.');const p=path.join(root,n.slice(1));if(!fs.existsSync(p)||!hash(fs.readFileSync(p)).startsWith(path.basename(n,'.png')))throw Error('Existing Automaton artwork is missing or differs. No files changed.');}
 const writes=new Map([[jsPath,Buffer.from(js)],[cssPath,Buffer.from(css)]]),manifestPath=path.join(root,'assets/manifest.json'),manifestBefore=fs.readFileSync(manifestPath,'utf8'),manifest=JSON.parse(manifestBefore);if(!Array.isArray(manifest.assets))throw Error('The media manifest was not recognized. No files changed.');
 if(!Array.isArray(config.media)||config.media.length!==3)throw Error('Incomplete update media list. No files changed.');
 for(const f of config.media){
  if(!/^assets\/(?:images\/[a-f0-9]{24}\.png|audio\/[a-f0-9]{24}\.mp3)$/.test(f.path))throw Error('Invalid update path. No files changed.');
  const b=fs.readFileSync(path.join(payload,f.path));if(b.length!==f.bytes||hash(b)!==f.sha256)throw Error('Incomplete update download. No files changed.');const p=path.join(root,f.path);if(fs.existsSync(p)){if(!fs.readFileSync(p).equals(b))throw Error('Existing hash-named media differs. No files changed.');}else writes.set(p,b);
  const entries=manifest.assets.filter(a=>a.path===f.path);if(entries.length>1||entries.some(a=>a.sha256!==f.sha256||a.bytes!==f.bytes))throw Error('Conflicting media record. No files changed.');if(!entries.length)manifest.assets.push(f);
 }
 for(const ref of [config.icon,config.coin_sound,config.ball])if(!config.media.some(a=>'/'+a.path===ref))throw Error('Incomplete media references. No files changed.');
 if(JSON.stringify(manifest)!==JSON.stringify(JSON.parse(manifestBefore)))writes.set(manifestPath,Buffer.from(JSON.stringify(manifest,null,2)+'\n'));
 const changes=[...writes].filter(([p,b])=>!fs.existsSync(p)||!fs.readFileSync(p).equals(b));if(!changes.length){console.log('Done. The Automaton cloth and centered glass update is already installed.');return;}
 const parent=path.join(root,'_migration-backups');fs.mkdirSync(parent,{recursive:true});const backup=fs.mkdtempSync(path.join(parent,'automaton-interior-')),old=new Map();
 for(const[p]of changes){const b=fs.existsSync(p)?fs.readFileSync(p):null;old.set(p,b);if(b){const dest=path.join(backup,path.relative(root,p));fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,b);}}
 let count=0;try{for(const[p,b]of changes){fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,b);if(++count>=failAfterWrites)throw Error('Simulated write failure.');}}
 catch(error){for(const[p,b]of old)if(b)fs.writeFileSync(p,b);else fs.rmSync(p,{force:true});throw Error(error.message+' Original files were restored.');}
 console.log('Done. Reload Casey and reopen Automaton. The gaps have cloth backing, the AI-upscaled ball is centered, and the dotted ring is removed.');console.log('Previous files: '+backup);
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{install(path.resolve(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'../..')));}catch(error){console.error(error.message);process.exitCode=1;}}
