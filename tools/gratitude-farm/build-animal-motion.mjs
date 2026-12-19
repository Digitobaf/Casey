/* Make a separate, private motion mockup from the approved installed farm. */
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {Zip} from './build-local.mjs';
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
export function buildAnimalMotion(root,{home=os.homedir(),sources=[]}={}){
 const payload=path.join(root,'tools/gratitude-farm/animal-motion'),spec=JSON.parse(fs.readFileSync(path.join(payload,'sources.json'),'utf8'));
 if(spec.version!==1)throw Error('Unsupported animal motion kit. No files changed.');
 const original=path.join(root,'Gratitude-Farm-Outdoor-Mockup.html');
 if(!fs.existsSync(original))throw Error('Extract this kit into the existing outdoor farm folder first. No files changed.');
 const raw=fs.readFileSync(original,'utf8'),dataStart=raw.indexOf('const DATA=')+11,dataEnd=raw.indexOf(';</script>',dataStart),appStart=raw.lastIndexOf('<script>')+8,appEnd=raw.indexOf('</script>',appStart);
 if(dataStart<11||dataEnd<0||appStart<8||appEnd<0)throw Error('The existing farm format was not recognized. No files changed.');
 const app=raw.slice(appStart,appEnd);
 if(hash(app)!==spec.baseAppSha256)throw Error('Use a copy of the approved four-direction walking preview for this separate mockup. The existing farm was retained. No files changed.');
 const data=JSON.parse(raw.slice(dataStart,dataEnd)),folders=[root,path.dirname(root),path.join(home,'Downloads')],candidates=new Set(sources),groups={};
 for(const dir of folders)if(fs.existsSync(dir))for(const e of fs.readdirSync(dir,{withFileTypes:true}))if(e.isFile()&&/^gfarm_part[14]_.*\.zip$/i.test(e.name))candidates.add(path.join(dir,e.name));
 for(const file of candidates){const zip=new Zip(file);for(const group of ['animals','sprites'])if(!groups[group]&&Object.values(spec.images).filter(r=>r.group===group).every(r=>zip.has(r.path)))groups[group]=zip;}
 for(const group of ['animals','sprites'])if(!groups[group])throw Error('Keep '+(group==='animals'?'gfarm_part4_animals.zip':'gfarm_part1_sprites.zip')+' beside the command, in the parent folder or Downloads. No files changed.');
 for(const [key,r]of Object.entries(spec.images)){const b=groups[r.group].read(r.path);if(b.length!==r.bytes||hash(b)!==r.sha256)throw Error('An original sprite differs from the reviewed handoff: '+r.path);data.images[key]='data:image/png;base64,'+b.toString('base64');}
 data.animalMotion={poses:spec.poses,species:spec.species,peteEmote:spec.peteEmote,dogCapture:spec.dogCapture};
 // This separate visual mockup opens directly in the yard and is silent.
 data.audio={};data.titleVideo=null;data.titleProfile=null;
 const module=fs.readFileSync(path.join(payload,'app.js'),'utf8');
 const html=raw.slice(0,dataStart)+JSON.stringify(data)+raw.slice(dataEnd,appEnd+9)+'<script>'+module+'</script>'+raw.slice(appEnd+9);
 const bytes=Buffer.from(html),output=path.join(root,'Gratitude-Farm-Animal-Motion-Mockup.html'),result={output,bytes:bytes.length,sha256:hash(bytes),approvedFarmUnchanged:true};
 if(fs.existsSync(output)){if(fs.readFileSync(output).equals(bytes))return {...result,changed:false};throw Error('A different animal motion mockup already exists. Keep it or use another copy of the farm folder. No files changed.');}
 const tmp=output+'.building-'+crypto.randomBytes(6).toString('hex');
 try{fs.writeFileSync(tmp,bytes,{flag:'wx'});if(!fs.readFileSync(tmp).equals(bytes))throw Error('Build verification failed.');if(fs.existsSync(output))throw Error('An animal mockup was created during the build.');fs.renameSync(tmp,output);}catch(e){fs.rmSync(tmp,{force:true});throw e;}
 console.log('Built '+output+'\nThe approved outdoor farm, Casey, Lara and saves were not changed.');return {...result,changed:true};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 try{buildAnimalMotion(path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..'),{sources:process.argv.slice(2)});}catch(e){console.error(e.message);process.exitCode=1;}
}
