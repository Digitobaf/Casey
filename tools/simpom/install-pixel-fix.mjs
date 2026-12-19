import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import {fileURLToPath} from 'node:url';
const digest=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
export function install(root){
 console.log('Checking SimPom update files...');
 const payload=path.join(root,'updates','simpom-v16'),config=JSON.parse(fs.readFileSync(path.join(payload,'install.json'),'utf8'));
 for(const f of config.runtime){const p=path.join(payload,f.path);if(!fs.existsSync(p)||digest(p)!==f.sha256)throw Error('The update is incomplete: '+f.path+'. Extract the whole ZIP again.');}
 const unchanged=config.runtime.every(f=>fs.existsSync(path.join(root,f.path))&&digest(path.join(root,f.path))===f.sha256);
 for(const[name,hashes]of Object.entries(config.allowedInstalled)){
  const p=path.join(root,name);if(!fs.existsSync(p))throw Error('Missing '+name+'. Extract beside your existing SimPom.html.');
  if(!unchanged&&!hashes.includes(digest(p)))throw Error('Your '+name+' contains changes this installer cannot safely merge. No app code was changed. Keep your files and share this message with Codex.');
 }
 for(const[name,hashes]of Object.entries(config.allowedOptional||{})){
  const p=path.join(root,name);if(fs.existsSync(p)&&!hashes.includes(digest(p)))throw Error('Your '+name+' contains newer local changes. No app code was changed.');
 }
 const installedManifest=JSON.parse(fs.readFileSync(path.join(root,'assets','manifest.json'),'utf8'));
 if(!/^simpom-picks\/\d+$/.test(installedManifest.schema))throw Error('Choose your standalone SimPom folder, not the Casey main folder. No app code was changed.');
 const manifest=JSON.parse(fs.readFileSync(path.join(payload,'assets','manifest.json'),'utf8'));
 console.log('Checking '+Object.keys(manifest.assets).length+' installed media files...');
 for(const[name,meta]of Object.entries(manifest.assets)){
  const p=path.join(root,name);if(!fs.existsSync(p))throw Error('Missing media: '+name+'. Keep your existing v15 assets and extract all new media from this ZIP. No app code was changed.');
  if(digest(p)!==meta.sha256)throw Error('Media checksum mismatch: '+name+'. No app code was changed.');
 }
 if(unchanged){console.log('Done. This SimPom update is already installed. Reopen SimPom.html.');return;}
 const backup=path.join(root,'_simpom-backups','v16-'+Date.now());fs.mkdirSync(backup,{recursive:true});const existed=new Set();
 for(const f of config.runtime){const p=path.join(root,f.path);if(fs.existsSync(p)){const b=path.join(backup,f.path);fs.mkdirSync(path.dirname(b),{recursive:true});fs.copyFileSync(p,b);existed.add(f.path);}}
 try{for(const f of config.runtime){const p=path.join(root,f.path);fs.mkdirSync(path.dirname(p),{recursive:true});fs.copyFileSync(path.join(payload,f.path),p);}}
 catch(error){for(const f of config.runtime){const p=path.join(root,f.path);if(existed.has(f.path))fs.copyFileSync(path.join(backup,f.path),p);else if(fs.existsSync(p))fs.unlinkSync(p);}throw error;}
 console.log('Done. Reopen the same SimPom.html. All matching UI files are installed.');console.log('Open Build Mode (house) to choose your local music folder.');console.log('Your previous app files are backed up under _simpom-backups.');
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 try{install(path.resolve(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'../..')));}catch(error){console.error(error.message);process.exitCode=1;}
}
