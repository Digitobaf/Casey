/* Private walking comparison. Import the owner's media locally, without rebuilding the farm. */
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {Zip} from './build-local.mjs';
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const uri=(b,mime)=>'data:'+mime+';base64,'+b.toString('base64');
export function buildPeteWalk(root,{sources=[],home=os.homedir(),interactive=false}={}){
 const payload=path.join(root,'tools/gratitude-farm/pete-walk');
 const spec=JSON.parse(fs.readFileSync(path.join(payload,'sources.json'),'utf8'));
 if(spec.version!==1)throw Error('Unsupported walking test.');
 const folders=[root,path.dirname(root),path.join(home,'Downloads')];
 const files=[...sources];
 for(const dir of folders)if(fs.existsSync(dir))for(const e of fs.readdirSync(dir,{withFileTypes:true}))if(e.isFile()&&/^gfarm_part1_sprites(?:\s*\(\d+\))?\.zip$/i.test(e.name))files.push(path.join(dir,e.name));
 const records=Object.values(spec.images);
 let zip;
 function inspect(file){const z=new Zip(file);if(records.every(r=>z.has(r.path)))zip=z;}
 for(const file of files)if(!zip)inspect(file);
 if(!zip&&interactive&&process.platform==='win32'){
  const script="[Console]::OutputEncoding=New-Object System.Text.UTF8Encoding;Add-Type -AssemblyName System.Windows.Forms;$d=New-Object System.Windows.Forms.OpenFileDialog;$d.Title='Select gfarm_part1_sprites.zip';$d.Filter='Sprite pack (*.zip)|*.zip';if($d.ShowDialog() -eq 'OK'){$d.FileName}";
  const r=spawnSync('powershell.exe',['-NoProfile','-STA','-Command',script],{encoding:'utf8',windowsHide:true});
  if(r.status===0&&r.stdout.trim())inspect(r.stdout.trim());
 }
 if(!zip)throw Error('Put gfarm_part1_sprites.zip beside this command or in Downloads. No files changed.');
 const images={};
 for(const [key,r]of Object.entries(spec.images)){
  const b=zip.read(r.path);if(b.length!==r.bytes||hash(b)!==r.sha256)throw Error('The sprite differs from the reviewed pack: '+r.path);
  images[key]=uri(b,'image/png');
 }
 let recording;
 for(const dir of folders)if(!recording&&fs.existsSync(dir))for(const e of fs.readdirSync(dir,{withFileTypes:true}))if(e.isFile()&&/^(?:btn_title_640x480|original-title)(?:\s*\(\d+\))?\.mp4$/i.test(e.name)){
  const file=path.join(dir,e.name);if(fs.statSync(file).size!==spec.recording.bytes)continue;
  const b=fs.readFileSync(file);if(hash(b)===spec.recording.sha256){recording=b;break;}
 }
 if(!recording)throw Error('Put the supplied btn_title_640x480.mp4 beside this command or in Downloads. No files changed.');
 const data={images,frames:spec.frames,clips:spec.clips,recording:uri(recording,'video/mp4'),fps:30000/1001};
 const template=fs.readFileSync(path.join(payload,'template.html'),'utf8'),app=fs.readFileSync(path.join(payload,'app.js'),'utf8');
 const bytes=Buffer.from(template.replace('__DATA__',()=>JSON.stringify(data)).replace('__APP__',()=>app));
 const output=path.join(root,'Pete-Walking-Comparison.html');
 const result={output,bytes:bytes.length,sha256:hash(bytes),farmChanged:false};
 if(fs.existsSync(output)){
  if(fs.readFileSync(output).equals(bytes))return {...result,changed:false};
  throw Error('A different Pete-Walking-Comparison.html already exists. Use a new test folder to retain it. No files changed.');
 }
 const tmp=output+'.building-'+crypto.randomBytes(6).toString('hex');
 try{fs.writeFileSync(tmp,bytes,{flag:'wx'});if(!fs.readFileSync(tmp).equals(bytes))throw Error('Build verification failed.');if(fs.existsSync(output))throw Error('A walking test was created during the build.');fs.renameSync(tmp,output);}catch(e){fs.rmSync(tmp,{force:true});throw e;}
 console.log('Built '+output+'\nThe outdoor mockup, Casey, Lara and saves were not changed.');
 return {...result,changed:true};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 try{buildPeteWalk(path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..'),{sources:process.argv.slice(2),interactive:true});}catch(e){console.error(e.message);process.exitCode=1;}
}
