/* Assemble a private, standalone preview from the owner's game media. */
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {Zip,pngIndices} from './build-local.mjs';
const here=path.dirname(fileURLToPath(import.meta.url));
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
function choose(){
 if(process.platform!=='win32')return [];
 const script="[Console]::OutputEncoding=New-Object System.Text.UTF8Encoding;Add-Type -AssemblyName System.Windows.Forms;$d=New-Object System.Windows.Forms.OpenFileDialog;$d.Title='Select the gfarm ZIP parts and original gratitude handoff ZIP';$d.Filter='Gratitude asset ZIPs (*.zip)|*.zip';$d.Multiselect=$true;if($d.ShowDialog() -eq 'OK'){ConvertTo-Json -InputObject @($d.FileNames) -Compress}";
 const r=spawnSync('powershell.exe',['-NoProfile','-STA','-Command',script],{encoding:'utf8',windowsHide:true});
 if(r.status!==0||r.error)throw Error('The picker could not open. Put the asset ZIPs beside Build Gratitude Farm Outdoor.cmd.');
 return r.stdout.trim()?JSON.parse(r.stdout.trim()):[];
}
export function buildOutdoor(root,{sources=[],search=true,interactive=false,home=os.homedir()}={}){
 const payload=path.join(root,'tools/gratitude-farm/outdoor');
 const spec=JSON.parse(fs.readFileSync(path.join(payload,'sources.json'),'utf8'));
 if(spec.version!==2)throw Error('Unsupported outdoor code kit.');
 const records=[...Object.values(spec.images),...Object.values(spec.audio),...['font','palette','charmap'].map(k=>spec[k])];
 const candidates=new Set(sources.map(p=>path.resolve(p))),folders=new Set([root,path.dirname(root),path.join(home,'Downloads')]);
 if(search)for(const dir of folders)if(fs.existsSync(dir))for(const e of fs.readdirSync(dir,{withFileTypes:true}))if(e.isFile()&&/^(?:gfarm_|codex_handoff_hm_gratitude).*\.zip$/i.test(e.name))candidates.add(path.join(dir,e.name));
 const groups={},zips=[];
 function inspect(file){
  const zip=new Zip(file);zips.push(zip);
  for(const group of Object.keys(spec.groups))if(!groups[group]&&records.filter(r=>r.group===group).every(r=>zip.has(r.path)))groups[group]=zip;
 }
 for(const f of candidates)inspect(f);
 let missing=Object.keys(spec.groups).filter(k=>!groups[k]);
 if(missing.length&&interactive){console.log('Still needed: '+missing.map(k=>spec.groups[k]).join(', '));for(const f of choose())inspect(f);missing=Object.keys(spec.groups).filter(k=>!groups[k]);}
 if(missing.length)throw Error('Missing local ZIPs: '+missing.map(k=>spec.groups[k]).join(', ')+'. No files changed.');
 function read(r){const b=r.group==='kit'?fs.readFileSync(path.join(root,r.path)):groups[r.group].read(r.path);if(b.length!==r.bytes||hash(b)!==r.sha256)throw Error('A source file differs from the reviewed pack: '+r.path);return b;}
 const uri=(b,mime)=>'data:'+mime+';base64,'+b.toString('base64');
 const embed=r=>uri(read(r),r.mime),json=r=>JSON.parse(read(r).toString('utf8'));
 for(const r of records)read(r);
 const images=Object.fromEntries(Object.entries(spec.images).map(([k,r])=>[k,embed(r)]));
 const audio=Object.fromEntries(Object.entries(spec.audio).map(([k,r])=>[k,embed(r)]));
 // These optional files stay on the owner's computer; no substitute game media is used.
 function optional(names,zipNames,maxBytes){
  for(const name of names)for(const folder of folders)if(fs.existsSync(folder)){const found=fs.readdirSync(folder,{withFileTypes:true}).find(e=>e.isFile()&&e.name.replace(/\s*\(\d+\)(?=\.[^.]+$)/,'').toLowerCase()===name.toLowerCase());if(found){const p=path.join(folder,found.name);if(fs.statSync(p).size>maxBytes)throw Error('Optional media is too large: '+found.name);return fs.readFileSync(p);}}
  for(const z of zips)for(const p of zipNames)if(z.has(p)){const b=z.read(p);if(b.length>maxBytes)throw Error('Optional media is too large: '+p);return b;}
  return null;
 }
 const title=optional(['btn_title_640x480.mp4','original-title.mp4','title_screen_video_320x240_t36-98.mp4'],['gratitude_farm_pack/title/title_screen_video_320x240_t36-98.mp4','original-title.mp4'],128*1024*1024);
 if(!title)throw Error('Missing btn_title_640x480.mp4. Put the supplied MP4 beside this command or in Downloads. No files changed.');
 if(hash(title)!==spec.titleRecording.sha256)throw Error('Use the supplied btn_title_640x480.mp4 for the verified title and walking frames. No files changed.');
 if(title&&(title.length<12||title.subarray(4,8).toString()!=='ftyp'))throw Error('The original title must be an MP4 file.');
 for(const name of ['dog','horse']){const b=optional([name+'.png'],['gratitude_farm_pack/animals/'+name+'.png',name+'.png'],4*1024*1024);if(b){if(!b.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10])))throw Error('Expected a PNG for '+name);images[name]=uri(b,'image/png');}}
 const gameplay=optional(['btn_gameplay_ImItpMcTDFo_640x480.mp4'],[],128*1024*1024);
 if(!gameplay&&!images.dog)throw Error('Missing btn_gameplay_ImItpMcTDFo_640x480.mp4. Put the supplied MP4 beside this command or in Downloads. No files changed.');
 if(gameplay&&hash(gameplay)!==spec.gameplayRecording.sha256)throw Error('The gameplay video differs from the reviewed recording.');
 const palettes=json(spec.palette);
 const data={images,audio,walk:spec.walk,brush:spec.brush,gameplayRecording:spec.gameplayRecording,gameplayVideo:gameplay?uri(gameplay,'video/mp4'):null,idleDown:spec.idleDown,idleUp:spec.idleUp,motion:spec.motion,titleRecording:spec.titleRecording,titleProfile:title&&hash(title)===spec.titleRecording.sha256?spec.titleRecording:null,fontIndices:pngIndices(read(spec.font)).toString('base64'),fontPalette:palettes[Object.keys(palettes).find(k=>k.startsWith('clutC_'))],charmap:json(spec.charmap).glyphs,titleVideo:title?uri(title,'video/mp4'):null};
 const code={};for(const name of ['app.js','template.html']){const b=fs.readFileSync(path.join(payload,name)),r=spec.code[name];if(b.length!==r.bytes||hash(b)!==r.sha256)throw Error('Incomplete code kit: '+name);code[name]=b.toString('utf8');}
 const bytes=Buffer.from(code['template.html'].replace('__EMBED__',()=>JSON.stringify(data)).replace('__APP__',()=>code['app.js']));
 const output=path.join(root,'Gratitude-Farm-Outdoor-Mockup.html');
 const result={output,bytes:bytes.length,sha256:hash(bytes),originalTitlePresent:!!title,dogPresent:!!images.dog,horsePresent:!!images.horse,dogFromRecording:!!gameplay};
 let previous=null,backup=null;
 if(fs.existsSync(output)){
  previous=fs.readFileSync(output);if(previous.equals(bytes))return {...result,changed:false};
  if(!(spec.upgradeFromSha256||[]).includes(hash(previous)))throw Error('A different outdoor mockup already exists. Extract the kit into a new folder to keep it. No files changed.');
  backup=path.join(root,'Gratitude-Farm-Outdoor-Mockup.before-title-update.'+hash(previous).slice(0,12)+'.html');
  if(fs.existsSync(backup)){if(!fs.readFileSync(backup).equals(previous))throw Error('An existing backup differs. No files changed.');}
  else{fs.writeFileSync(backup,previous,{flag:'wx'});if(!fs.readFileSync(backup).equals(previous))throw Error('Backup verification failed.');}
 }
 const temporary=output+'.building-'+crypto.randomBytes(6).toString('hex');let fd;
 try{
  fd=fs.openSync(temporary,'wx');fs.writeFileSync(fd,bytes);fs.fsyncSync(fd);fs.closeSync(fd);fd=undefined;
  if(!fs.readFileSync(temporary).equals(bytes))throw Error('Output verification failed.');
  if(previous&&!fs.readFileSync(output).equals(previous))throw Error('The previous mockup changed during the build.');
  if(!previous&&fs.existsSync(output))throw Error('A mockup was created during the build.');
  fs.renameSync(temporary,output);
 }catch(e){if(fd!==undefined)fs.closeSync(fd);fs.rmSync(temporary,{force:true});throw e;}
 console.log('Built: '+output);
 if(!title)console.log('Put btn_title_640x480.mp4 beside this command or in Downloads for original title playback and the corrected recorded walking frames. A silent texture preview is used when it is absent.');
 if(!images.dog||!images.horse)console.log('Original dog/horse sprites are missing from the lean pack. Optional dog.png and horse.png can be imported beside this command.');
 console.log('Open Gratitude-Farm-Outdoor-Mockup.html. Casey, Lara and existing diaries were not changed.');
 return {...result,changed:true,backup};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 try{buildOutdoor(path.resolve(here,'../..'),{sources:process.argv.slice(2),interactive:true});}
 catch(e){console.error(e.message);process.exitCode=1;}
}
