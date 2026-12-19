/* Build the private complete-day program from the owner's approved farm and media. */
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {Zip} from './build-local.mjs';
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
export function buildDaySequence(root,{home=os.homedir(),sources=[]}={}){
 const payload=path.join(root,'tools/gratitude-farm/day-sequence'),spec=JSON.parse(fs.readFileSync(path.join(payload,'sources.json'),'utf8'));
 if(spec.version!==1)throw Error('Unsupported day sequence kit.');
 const original=path.join(root,'Gratitude-Farm-Outdoor-Mockup.html');
 if(!fs.existsSync(original))throw Error('Extract this kit into the existing approved outdoor farm folder. No files changed.');
 const raw=fs.readFileSync(original,'utf8'),dataStart=raw.indexOf('const DATA=')+11,dataEnd=raw.indexOf(';</script>',dataStart),appStart=raw.lastIndexOf('<script>')+8,appEnd=raw.indexOf('</script>',appStart);
 if(dataStart<11||dataEnd<0||appStart<8||appEnd<0||hash(raw.slice(appStart,appEnd))!==spec.baseAppSha256)throw Error('The approved walking farm was not recognized. Your existing files were retained.');
 const data=JSON.parse(raw.slice(dataStart,dataEnd)),folders=[root,path.dirname(root),path.join(home,'Downloads')],candidates=new Set(sources),groups={};
 const records=[...Object.values(spec.images),...Object.values(spec.audio),spec.boot,...Object.values(spec.calmAnimals.frames).map(r=>({...r,group:'calm'}))];
 for(const dir of folders)if(fs.existsSync(dir))for(const e of fs.readdirSync(dir,{withFileTypes:true}))if(e.isFile()&&/^(?:gfarm_part[1234]_.*|gfarm_pete_dog_animals.*|codex_handoff_hm_gratitude.*)\.zip$/i.test(e.name))candidates.add(path.join(dir,e.name));
 for(const file of candidates){const z=new Zip(file);for(const group of ['animals','sprites','ui','sound','legacy','calm'])if(!groups[group]&&records.filter(r=>r.group===group).every(r=>z.has(r.path)))groups[group]=z;}
 for(const group of ['animals','sprites','ui','sound','legacy'])if(!groups[group])throw Error('Keep the original gfarm parts 1–4 and codex_handoff_hm_gratitude.zip beside this command, in its parent folder or Downloads. No files changed.');
 for(const [key,r]of Object.entries(spec.images)){const b=groups[r.group].read(r.path);if(b.length!==r.bytes||hash(b)!==r.sha256)throw Error('An original sprite differs from the reviewed handoff: '+r.path);data.images[key]='data:image/png;base64,'+b.toString('base64');}
 if(!groups.calm)throw Error('Keep gfarm_pete_dog_animals.zip beside this command or in Downloads. No files changed.');
 for(const [key,r]of Object.entries(spec.calmAnimals.frames)){const b=groups.calm.read(r.path);if(b.length!==r.bytes||hash(b)!==r.sha256)throw Error('A calm animal frame differs: '+r.path);data.images[key]='data:image/png;base64,'+b.toString('base64');}
 for(const [key,r]of Object.entries(spec.bundledImages)){const b=fs.readFileSync(path.join(payload,r.path));if(b.length!==r.bytes||hash(b)!==r.sha256)throw Error('The generated spring artwork differs: '+r.path);data.images[key]='data:'+r.mime+';base64,'+b.toString('base64');}
 for(const [key,r]of Object.entries(spec.audio)){const b=groups[r.group].read(r.path);if(b.length!==r.bytes||hash(b)!==r.sha256)throw Error('An original effect differs from the reviewed handoff: '+r.path);data.audio[key]='data:audio/ogg;base64,'+b.toString('base64');}
 function recording(record){
  for(const dir of folders)if(fs.existsSync(dir))for(const e of fs.readdirSync(dir,{withFileTypes:true}))if((e.isFile()||e.isSymbolicLink())&&e.name.replace(/\s*\(\d+\)(?=\.[^.]+$)/i,'')===record.name){const file=path.join(dir,e.name);if(fs.statSync(file).size!==record.bytes)continue;const b=fs.readFileSync(file);if(hash(b)===record.sha256)return b;}
  throw Error('Keep '+record.name+' beside this command, in its parent folder or Downloads. No files changed.');
 }
 for(const [key,r]of Object.entries(spec.looseAudio)){const b=recording(r);data.audio[key]='data:'+r.mime+';base64,'+b.toString('base64');}
 delete data.audio.step_native;
 const pickup=recording({...spec.pickupRecording,name:'btn_feeding_chicken_short.mp4'}),boot=groups.legacy.read(spec.boot.path);
 if(boot.length!==spec.boot.bytes||hash(boot)!==spec.boot.sha256)throw Error('The original PS1 boot recording differs from the handoff.');
 data.bootVideo='data:video/mp4;base64,'+boot.toString('base64');
 delete data.springVideo;data.springScene=spec.springScene;
 data.wateringVideo='data:video/mp4;base64,'+recording(spec.wateringRecording).toString('base64');
 if(!data.titleVideo||!data.gameplayVideo)throw Error('The approved farm must include both original recordings. No files changed.');
 delete data.images.horse;delete data.audio.chicken_cluck;
 data.animalMotion={poses:spec.poses,species:spec.species,peteEmote:spec.peteEmote,dogCapture:spec.dogCapture,watering:spec.watering,pickup:spec.pickup,cowCapture:spec.cowCapture,pickupVideo:'data:video/mp4;base64,'+pickup.toString('base64')};
 data.calmAnimals=spec.calmAnimals;data.titleControls=spec.titleControls;data.wateringPosition=spec.wateringPosition;data.fieldIdle=spec.fieldIdle;
 // Register the additive controllers in the SAME script turn as the base.
 // Image load callbacks must not start the old media loader between scripts.
 const modules=['ground.js','animals.js','spring.js','app.js','startup.js','window.js'].map(n=>fs.readFileSync(path.join(payload,n),'utf8')).join('\n');
 const html=raw.slice(0,dataStart)+JSON.stringify(data)+raw.slice(dataEnd,appEnd)+'\n'+modules+raw.slice(appEnd),bytes=Buffer.from(html),output=path.join(root,'Gratitude-Farm.html');
 const result={output,bytes:bytes.length,sha256:hash(bytes),previousFarmRetained:true};
 let previous;
 if(fs.existsSync(output)){
  previous=fs.readFileSync(output);if(previous.equals(bytes))return {...result,changed:false};
  const oldHash=hash(previous);if(!spec.replaceablePrograms.includes(oldHash))throw Error('An unrecognized Gratitude-Farm.html already exists. Your file was retained.');
  const backup=output+'.before-revisions-'+oldHash.slice(0,12)+'.bak';
  if(fs.existsSync(backup)){if(!fs.readFileSync(backup).equals(previous))throw Error('An existing backup differs. Your files were retained.');}else fs.writeFileSync(backup,previous,{flag:'wx'});
 }
 const tmp=output+'.building-'+crypto.randomBytes(6).toString('hex');
 try{fs.writeFileSync(tmp,bytes,{flag:'wx'});if(!fs.readFileSync(tmp).equals(bytes))throw Error('Build verification failed.');if(fs.existsSync(output)&&(!previous||!fs.readFileSync(output).equals(previous)))throw Error('The program changed during the build.');fs.renameSync(tmp,output);}catch(e){fs.rmSync(tmp,{force:true});throw e;}
 console.log('Built '+output+'\nYour approved farm, earlier mockups, Casey and Lara were retained.');return {...result,changed:true};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 try{buildDaySequence(path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..'),{sources:process.argv.slice(2)});}catch(e){console.error(e.message);process.exitCode=1;}
}
