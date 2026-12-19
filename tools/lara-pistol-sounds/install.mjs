/* Patch Lara's pistol sound metadata only; import the three local MP3s. */
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const expected={pistols_draw:{frame:5,name:'LARA_DRAW',source:'sounds/mp3/009_LARA_DRAW.mp3',frames:13,loop:false},pistols_fire:{frame:0,name:'LARA_FIRE',source:'sounds/mp3/011_LARA_FIRE.mp3',frames:5,loop:true},pistols_holster:{frame:8,name:'LARA_HOLSTER',source:'sounds/mp3/010_LARA_HOLSTER.mp3',frames:13,loop:false}};
const quote=s=>"'"+s.replaceAll("'","''")+"'";
function power(script){const r=spawnSync('powershell.exe',['-NoProfile','-STA','-ExecutionPolicy','Bypass','-Command',script],{encoding:'utf8',windowsHide:true,maxBuffer:2e6});if(r.error||r.status!==0)throw Error('Could not read the local sound ZIP: '+(r.stderr||r.error?.message||''));return r.stdout.trim();}
function choose(root){for(const n of ['lara-pistol-sounds-handoff.zip','lara-pet-v3-full.zip'])if(fs.existsSync(path.join(root,n)))return path.join(root,n);if(process.platform!=='win32')throw Error('Pass the extracted handoff folder as the second argument. No files changed.');return power("[Console]::OutputEncoding=New-Object System.Text.UTF8Encoding;Add-Type -AssemblyName System.Windows.Forms;$d=New-Object System.Windows.Forms.OpenFileDialog;$d.Title='Choose lara-pistol-sounds-handoff.zip (or lara-pet-v3-full.zip)';$d.Filter='Lara sound ZIP (*.zip)|*.zip';if($d.ShowDialog() -eq 'OK'){[Console]::Write($d.FileName)}");}
function sourceFiles(source,records){
 if(fs.statSync(source).isDirectory())return{root:source,clean(){}};
 if(process.platform!=='win32')throw Error('Extract the handoff ZIP and pass its folder on this system. No files changed.');
 const temp=fs.mkdtempSync(path.join(os.tmpdir(),'lara-pistol-'));
 try{const list=path.join(temp,'files.json');fs.writeFileSync(list,JSON.stringify(records.map(r=>r.source)));power("$ErrorActionPreference='Stop';Add-Type -AssemblyName System.IO.Compression.FileSystem;$z=[IO.Compression.ZipFile]::OpenRead("+quote(source)+");try{$names=Get-Content -Raw -LiteralPath "+quote(list)+"|ConvertFrom-Json;foreach($n in $names){$e=$z.GetEntry($n);if($null -eq $e){throw ('Missing clip: '+$n)};$dest=Join-Path "+quote(temp)+" $n;[IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($dest))|Out-Null;[IO.Compression.ZipFileExtensions]::ExtractToFile($e,$dest,$true)}}finally{$z.Dispose()}");return{root:temp,clean:()=>fs.rmSync(temp,{recursive:true,force:true})};}catch(e){fs.rmSync(temp,{recursive:true,force:true});throw e;}
}
function validate(config){
 if(config.version!==1||config.media?.length!==3||config.patches?.length!==9)throw Error('Invalid pistol-sound kit. No files changed.');
 const sources=new Set();for(const f of config.media){if(!Object.values(expected).some(e=>e.source===f.source)||sources.has(f.source)||!/^assets\/lara\/audio\/[a-f0-9]{24}\.mp3$/.test(f.path)||!/^([a-f0-9]{64})$/.test(f.sha256)||f.path!==`assets/lara/audio/${f.sha256.slice(0,24)}.mp3`||!Number.isSafeInteger(f.bytes)||f.bytes<1||f.mime!=='audio/mpeg')throw Error('Invalid clip record. No files changed.');sources.add(f.source);}
 const seen=new Set();for(const p of config.patches){const e=expected[p.move],f=config.media.find(f=>f.source===e?.source),key=p.move+':'+p.view;if(!e||!['side','front','back'].includes(p.view)||seen.has(key)||p.frames!==e.frames||p.loop!==e.loop||JSON.stringify(p.sounds)!==JSON.stringify([{frame:e.frame,name:e.name,files:['/'+f.path]}]))throw Error('Invalid pistol cue. No files changed.');seen.add(key);}
}
export function patchManifest(doc,config){
 validate(config);if(doc.version!==3)throw Error('Install Lara v3 before applying this sound fix. No files changed.');const next=structuredClone(doc);
 for(const p of config.patches){const v=next.moves?.[p.move]?.views?.[p.view],part=v?.parts?.[0];if(v?.parts?.length!==1||part.frames!==p.frames||part.loop!==p.loop||!Array.isArray(part.sounds))throw Error('Unrecognized installed pistol animation. No files changed.');if(part.sounds.length&&JSON.stringify(part.sounds)!==JSON.stringify(p.sounds))throw Error('Custom pistol sounds need reconciliation. No files changed.');part.sounds=structuredClone(p.sounds);}
 return next;
}
export function install(root,{source,failAfterWrites=Infinity}={}){
 const config=JSON.parse(fs.readFileSync(path.join(root,'updates/lara-pistol-sounds-v1/patch.json'),'utf8'));validate(config);
 const appPath=path.join(root,'assets/apps/lara-manifest.json'),appBefore=fs.readFileSync(appPath),app=JSON.parse(appBefore),next=patchManifest(app,config);
 const manifestPath=path.join(root,'assets/manifest.json'),manifestBefore=fs.readFileSync(manifestPath),manifest=JSON.parse(manifestBefore);if(!Array.isArray(manifest.assets)||!manifest.apps?.includes('assets/apps/lara-manifest.json'))throw Error('Choose the existing Casey folder with Lara v3 installed. No files changed.');
 const writes=new Map();let imported=null;
 try{
  const missing=config.media.filter(f=>!fs.existsSync(path.join(root,f.path)));
  if(missing.length){source=source||choose(root);if(!source){console.log('Cancelled. No files changed.');return;}imported=sourceFiles(path.resolve(source),missing);}
  for(const f of config.media){const dest=path.join(root,f.path),b=fs.readFileSync(fs.existsSync(dest)?dest:path.join(imported.root,f.source));if(b.length!==f.bytes||sha(b)!==f.sha256)throw Error('The clip differs: '+f.source+'. No files changed.');if(!fs.existsSync(dest))writes.set(dest,b);const matches=manifest.assets.filter(a=>a.path===f.path);if(matches.length>1||matches.some(a=>a.sha256!==f.sha256||a.bytes!==f.bytes))throw Error('Conflicting sound record. No files changed.');if(!matches.length)manifest.assets.push({path:f.path,mime:f.mime,sha256:f.sha256,bytes:f.bytes});}
 }finally{imported?.clean();}
 if(JSON.stringify(next)!==JSON.stringify(app))writes.set(appPath,Buffer.from(JSON.stringify(next)+'\n'));
 if(JSON.stringify(manifest)!==JSON.stringify(JSON.parse(manifestBefore)))writes.set(manifestPath,Buffer.from(JSON.stringify(manifest,null,2)+'\n'));
 if(!writes.size){console.log('Done. Lara pistol sounds are already installed.');return;}
 const parent=path.join(root,'_migration-backups');fs.mkdirSync(parent,{recursive:true});const backup=fs.mkdtempSync(path.join(parent,'lara-pistol-sounds-')),old=new Map();for(const[p]of writes){const b=fs.existsSync(p)?fs.readFileSync(p):null;old.set(p,b);if(b){const dest=path.join(backup,path.relative(root,p));fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,b);}}
 let count=0;try{for(const[p,b]of writes){fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,b);if(++count>=failAfterWrites)throw Error('Simulated write failure.');}}catch(e){for(const[p,b]of old)if(b)fs.writeFileSync(p,b);else fs.rmSync(p,{force:true});throw Error(e.message+' Original files were restored.');}
 console.log('Done. Reload Casey. Lara now has draw, firing and holster sounds.');console.log('Previous files: '+backup);
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{install(path.resolve(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'../..')),{source:process.argv[3]});}catch(e){console.error(e.message);process.exitCode=1;}}
