/* Install into the actual Casey folder; preserve unrelated local edits and private files. */
import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import {spawnSync} from 'node:child_process';import {fileURLToPath} from 'node:url';
const sha=b=>crypto.createHash('sha256').update(b).digest('hex'),read=p=>fs.readFileSync(p),digest=p=>sha(read(p));
const START='<!-- BEGIN CASEY SIMPOM PROGRAM v1 -->',END='<!-- END CASEY SIMPOM PROGRAM -->';
export function install(root,{sourcePath,failAfterWrites=Infinity}={}){
 root=path.resolve(root);const payload=path.join(root,'updates/simpom-casey-v1'),config=JSON.parse(fs.readFileSync(path.join(payload,'install.json'),'utf8'));
 const full=n=>{if(path.isAbsolute(n)||n.split(/[\\/]/).some(s=>s==='..'||!s))throw Error('Invalid update path.');return path.join(root,n);};
 for(const f of config.payload){const p=path.join(payload,f.path);if(!fs.existsSync(p)||digest(p)!==f.sha256)throw Error('Update checksum mismatch: '+f.path+'. Extract the whole ZIP again. No app code was changed.');}
 const htmlPath=full('Caseys-Room-with-Mood-Ring.html'),manifestPath=full('assets/manifest.json'),serverPath=full('aim-local/asset-server.mjs');
 const html=read(htmlPath).toString('utf8'),manifest=JSON.parse(read(manifestPath)),server=read(serverPath).toString('utf8'),block=read(path.join(payload,'desktop-program.html')).toString('utf8').trimEnd();
 if(manifest.format!=='caseys-assets-v1'||!Array.isArray(manifest.assets)||!html.includes('<!-- END CASEY TAMASCAPE PROGRAM -->')||!html.includes('id="caseyTamaScapeProgram"'))throw Error('Choose the existing split-layout Casey folder. No app code was changed.');
 let nextHtml=html;
 if(html.includes(START)){const a=html.indexOf(START),z=html.indexOf(END,a);if(z<0||html.slice(a,z+END.length)!==block||html.indexOf(START,a+1)>=0)throw Error('A different SimPom integration is already present. No app code was changed.');}
 else{if(html.includes('caseySimPomProgram')||html.split('</body></html>').length!==2)throw Error('The current HTML needs reconciliation before integration. No app code was changed.');nextHtml=html.replace('</body></html>',block+'\n</body></html>');}
 let nextServer=server;
 if(!server.includes('export async function serveAsset(')||!server.includes("if(!raw.startsWith('/assets/'))return false;")||!server.includes('const types={'))throw Error('Unrecognized public asset handler. No app code was changed.');
 for(const[ext,mime]of[['.css','text/css; charset=utf-8'],['.flac','audio/flac']]){const pattern=new RegExp("['\"]"+ext.replace('.','\\.')+"['\"]\\s*:");if(!pattern.test(nextServer))nextServer=nextServer.replace('const types={',`const types={'${ext}':'${mime}',`);}
 const nextManifest=structuredClone(manifest),known=new Map(nextManifest.assets.map(a=>[a.path,a]));
 for(const a of config.media){const existing=known.get(a.path);if(existing&&existing.sha256!==a.sha256)throw Error('Installed manifest conflicts with '+a.path+'. No app code was changed.');if(!existing){const{source,...meta}=a;nextManifest.assets.push(meta);known.set(a.path,meta);}}
 nextManifest.assets.sort((a,b)=>a.path.localeCompare(b.path,'en'));nextManifest.apps=[...new Set([...(nextManifest.apps||[]),...config.runtime.map(f=>f.path)])].sort();nextManifest.htmlSha256=sha(Buffer.from(nextHtml));nextManifest.htmlBytes=Buffer.byteLength(nextHtml);
 const writes=new Map([[htmlPath,Buffer.from(nextHtml)],[manifestPath,Buffer.from(JSON.stringify(nextManifest,null,2)+'\n')],[serverPath,Buffer.from(nextServer)]]);
 for(const f of config.runtime){const p=full(f.path),b=read(path.join(payload,f.path));if(fs.existsSync(p)&&digest(p)!==f.sha256)throw Error('Newer installed app code found: '+f.path+'. No app code was changed.');writes.set(p,b);}
 const mediaToCopy=[];
 for(const f of config.media){const dest=full(f.path);if(fs.existsSync(dest)){if(digest(dest)!==f.sha256)throw Error('Installed media checksum mismatch: '+f.path+'. No app code was changed.');continue;}mediaToCopy.push(f);}
 if(mediaToCopy.some(f=>f.source)){
  const candidates=[sourcePath,path.join(root,'SimPom'),path.join(root,'simpom'),root].filter(Boolean).map(p=>path.resolve(p.replace(/^"|"$/g,''))).map(p=>p.toLowerCase().endsWith('.html')?path.dirname(p):p);
  let source=candidates.find(p=>fs.existsSync(path.join(p,'SimPom.html'))&&fs.existsSync(path.join(p,'assets/manifest.json')));
  if(!source&&process.platform==='win32'){
   console.log('Choose SimPom.html from your existing standalone SimPom folder. Its media will be copied locally.');
   const dialog=spawnSync('powershell.exe',['-NoProfile','-STA','-Command',"Add-Type -AssemblyName System.Windows.Forms; $picker=New-Object System.Windows.Forms.OpenFileDialog; $picker.Title='Select your existing standalone SimPom.html'; $picker.Filter='SimPom.html|SimPom.html'; if($picker.ShowDialog() -eq 'OK'){[Console]::WriteLine($picker.FileName)}"],{encoding:'utf8'});const chosen=dialog.stdout?.trim();if(chosen)source=path.dirname(chosen);
  }
  if(!source)throw Error('Choose the existing standalone SimPom.html when prompted, or pass its folder as the second argument. No app code was changed.');
  for(const f of mediaToCopy.filter(f=>f.source)){const p=path.join(source,f.source);if(!fs.existsSync(p)||digest(p)!==f.sha256)throw Error('Missing or different SimPom media: '+f.source+'. Use your complete, updated standalone SimPom folder. No app code was changed.');f.copyFrom=p;}
 }
 for(const f of mediaToCopy.filter(f=>!f.source)){const p=path.join(payload,f.path);if(!fs.existsSync(p)||digest(p)!==f.sha256)throw Error('New icon checksum mismatch. No app code was changed.');f.copyFrom=p;}
 // Preflight every copied byte and destination before replacing any app code.
 const changes=[...writes].filter(([p,b])=>!fs.existsSync(p)||!read(p).equals(b));if(!changes.length&&!mediaToCopy.length){console.log('Done. SimPom is already integrated. Launch Casey as usual.');return{alreadyInstalled:true};}
 for(const f of mediaToCopy){const p=full(f.path);fs.mkdirSync(path.dirname(p),{recursive:true});fs.copyFileSync(f.copyFrom,p);if(digest(p)!==f.sha256)throw Error('Copy verification failed. No app code was changed.');}
 const backup=path.join(root,'_migration-backups','simpom-casey-'+Date.now());fs.mkdirSync(backup,{recursive:true});const old=new Map();
 for(const[p]of changes){const b=fs.existsSync(p)?read(p):null;old.set(p,b);if(b!==null){const to=path.join(backup,path.relative(root,p));fs.mkdirSync(path.dirname(to),{recursive:true});fs.writeFileSync(to,b);}}
 let count=0;
 try{for(const[p,b]of changes){fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,b);if(++count>=failAfterWrites)throw Error('Simulated copy failure.');}}
 catch(error){for(const[p,b]of old){if(b===null){if(fs.existsSync(p))fs.unlinkSync(p);}else fs.writeFileSync(p,b);}throw Error(error.message+' Original app code was restored.');}
 console.log('Done. Start Casey with Start AIM.cmd, then reload Firefox. Double-click the tomato SimPom icon.');console.log('Previous code is backed up under _migration-backups. Your standalone SimPom and private files were kept.');return{alreadyInstalled:false,backup,mediaCopied:mediaToCopy.length};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{install(process.argv[2]||path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..'),{sourcePath:process.argv[3]});}catch(e){console.error(e.message);process.exitCode=1;}}
