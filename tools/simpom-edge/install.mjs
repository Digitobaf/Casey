/* Patch console placement and local music controls in the installed Casey/SimPom files. */
import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import {fileURLToPath} from 'node:url';
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
export function install(root,{failAfterWrites=Infinity}={}){
 const payload=path.join(root,'updates/simpom-edge-v1'),config=JSON.parse(fs.readFileSync(path.join(payload,'patches.json'),'utf8')),writes=new Map();
 const allowed=new Set(['assets/apps/simpom/casey-widget.css','assets/apps/simpom/casey-widget.js','Caseys-Room-with-Mood-Ring.html','assets/apps/simpom/catalog-music.js']);
 for(const p of config.patches){if(!allowed.has(p.path))throw Error('Invalid patch path. No app code was changed.');const target=path.join(root,p.path);let text=writes.has(target)?writes.get(target).toString('utf8'):fs.readFileSync(target,'utf8');
  if(p.append){if(text.includes(p.append))continue;if(text.includes('SimPom edge placement v1'))throw Error('A different placement update is already present. No app code was changed.');text+=p.append;}
  else if(text.includes(p.after))continue;else if(text.split(p.before).length===2)text=text.replace(p.before,p.after);else throw Error('Newer placement code in '+p.path+' needs reconciliation. No app code was changed.');writes.set(target,Buffer.from(text));
 }
 const html=path.join(root,'Caseys-Room-with-Mood-Ring.html'),manifestPath=path.join(root,'assets/manifest.json'),manifest=JSON.parse(fs.readFileSync(manifestPath,'utf8'));if(manifest.format!=='caseys-assets-v1')throw Error('Choose the existing Casey folder. No app code was changed.');const nextHtml=writes.get(html)||fs.readFileSync(html);manifest.htmlSha256=sha(nextHtml);manifest.htmlBytes=nextHtml.length;writes.set(manifestPath,Buffer.from(JSON.stringify(manifest,null,2)+'\n'));
 const changes=[...writes].filter(([p,b])=>!fs.readFileSync(p).equals(b));if(!changes.length){console.log('Done. The SimPom console update is already installed.');return;}
 const backup=path.join(root,'_migration-backups','simpom-edge-'+Date.now());const old=new Map();for(const[p]of changes){const b=fs.readFileSync(p);old.set(p,b);const dest=path.join(backup,path.relative(root,p));fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,b);}
 let count=0;try{for(const[p,b]of changes){fs.writeFileSync(p,b);if(++count>=failAfterWrites)throw Error('Simulated copy failure.');}}catch(error){for(const[p,b]of old)fs.writeFileSync(p,b);throw Error(error.message+' Prior app code was restored.');}
 console.log('Done. Reload Casey and reopen SimPom. Drag the console to the left edge.');console.log('The object is shifted right; the fast-forward button skips Build/Buy music. Previous code is backed up under _migration-backups.');
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{install(path.resolve(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'../..')));}catch(error){console.error(error.message);process.exitCode=1;}}
