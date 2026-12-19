/* Add only the new skin/scene and still-scene display support to the installed app. */
import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import {fileURLToPath} from 'node:url';
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
export function install(root){
 const payload=path.join(root,'updates/tama-moonlit-v1'),config=JSON.parse(fs.readFileSync(path.join(payload,'additions.json'),'utf8')),app=path.join(root,'assets/apps/tamascape.html'),manifestPath=path.join(root,'assets/manifest.json');
 const original=fs.readFileSync(app),source=original.toString('utf8'),manifestBytes=fs.readFileSync(manifestPath),manifest=JSON.parse(manifestBytes);if(manifest.format!=='caseys-assets-v1')throw Error('Choose your existing Casey folder. No app code was changed.');
 const match=/<script id="tamaConfig"[^>]*>([\s\S]*?)<\/script>/.exec(source);if(!match)throw Error('The installed TamaScape needs reconciliation. No app code was changed.');
 const data=JSON.parse(match[1]);if(!Array.isArray(data.skins)||!Array.isArray(data.scenes))throw Error('Unrecognized TamaScape config. No app code was changed.');
 for(const[key,addition]of[['skins',config.skin],['scenes',config.scene]]){const old=data[key].find(v=>v.id===addition.id);if(old){if(old.image!==addition.image)throw Error('This skin/scene has newer local artwork. No app code was changed.');}else data[key].push(addition);}
 let next=source.slice(0,match.index)+match[0].replace(match[1],JSON.stringify(data))+source.slice(match.index+match[0].length);
 const patch=config.sceneRenderPatch;if(next.includes(patch.after)){}else if(next.split(patch.before).length===2)next=next.replace(patch.before,patch.after);else throw Error('The installed scene-display code has changed. No app code was changed; keep the newer file for reconciliation.');
 for(const f of config.media){if(!/^assets\/tamascape\/images\/[a-f0-9]{24}\.(svg|webp)$/.test(f.path))throw Error('Invalid media path.');const b=fs.readFileSync(path.join(payload,f.path));if(b.length!==f.bytes||sha(b)!==f.sha256)throw Error('Update media checksum mismatch. No app code was changed.');const p=path.join(root,f.path);if(fs.existsSync(p)&&sha(fs.readFileSync(p))!==f.sha256)throw Error('Existing media checksum mismatch. No app code was changed.');const old=manifest.assets.find(v=>v.path===f.path);if(old&&old.sha256!==f.sha256)throw Error('Installed manifest conflict. No app code was changed.');if(!old)manifest.assets.push(f);}
 manifest.assets.sort((a,b)=>a.path.localeCompare(b.path,'en'));const updated=Buffer.from(next),updatedManifest=Buffer.from(JSON.stringify(manifest,null,2)+'\n');
 if(original.equals(updated)&&manifestBytes.equals(updatedManifest)){console.log('Done. This Tama skin and scene are already installed.');return;}
 for(const f of config.media){const p=path.join(root,f.path);if(!fs.existsSync(p)){fs.mkdirSync(path.dirname(p),{recursive:true});fs.copyFileSync(path.join(payload,f.path),p);}}
 const backup=path.join(root,'_migration-backups','tama-moonlit-'+Date.now());fs.mkdirSync(path.join(backup,'assets/apps'),{recursive:true});fs.copyFileSync(app,path.join(backup,'assets/apps/tamascape.html'));fs.writeFileSync(path.join(backup,'assets/manifest.json'),manifestBytes);
 try{fs.writeFileSync(app,updated);fs.writeFileSync(manifestPath,updatedManifest);}catch(error){fs.writeFileSync(app,original);fs.writeFileSync(manifestPath,manifestBytes);throw error;}
 console.log('Done. Reload Casey, then close and reopen TamaScape.');console.log('Left button: Teal glitter skin. Middle button: Moonlit bedroom scene.');console.log('The bead chain is removed and the metal ring is retained. The bedroom is a still scene for Pollux to animate.');
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{install(path.resolve(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'../..')));}catch(error){console.error(error.message);process.exitCode=1;}}
