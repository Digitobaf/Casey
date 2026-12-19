/* Patch the installed SimPom rather than replacing its skin/data with our copy. */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const marker='/* SimPom local catalog music v1 */';
function once(text,from,to,label){const count=text.split(from).length-1;if(count!==1)throw Error(`Cannot recognize ${label} (${count} matches). No installed code was changed.`);return text.replace(from,to);}
export function patchPlayer(text){
 if(text.includes(marker))return text;
 text=once(text,'needsActivation&&state.running&&renderer.ready&&!selectionPending&&!document.hidden','needsActivation&&state.running&&!isNonLiveMode()&&renderer.ready&&!selectionPending&&!document.hidden','object activation');
 text=once(text,'stopChannel(name);if(!state.sound||document.hidden)return;','stopChannel(name);if(!state.sound||document.hidden||isNonLiveMode())return;','object sound guard');
 text=once(text,"if(!state.sound||document.hidden||a.dataset.object!==object().id)","if(!state.sound||document.hidden||isNonLiveMode()||a.dataset.object!==object().id)",'playlist guard');
 const hooks=`${marker}
const catalogMusic=window.SimPomCatalogMusic?.create({root,getState:()=>state,announce:say});
let lastAudioNonLiveMode=null;
function isNonLiveMode(){return state.catalogOpen||state.settingsOpen;}
function syncModeAudio(){
 const nonLive=isNonLiveMode();
 if(nonLive){for(const name of[...channels.keys()])if(name!=='selection')stopChannel(name);}
 else{
  catalogMusic?.pause();
  if(lastAudioNonLiveMode!==false){
   const activated=activateSelectedObject();
   if(run&&!activated&&!selectionPending){
    const resumeLoop=(spec,channel)=>{if(!spec)return;const e=typeof spec==='string'?{event:spec}:spec;if(e.loop??object().sounds[e.event]?.loop===true)sound(e,channel,true);};
    resumeLoop(run.sequence.sound,'ambient');resumeLoop(run.sequence.steps[run.index].sound,'effect');
   }
  }
 }
 lastAudioNonLiveMode=nonLive;catalogMusic?.sync();
}
`;
 text=once(text,"const canvas=q('.sp-canvas');",hooks+"const canvas=q('.sp-canvas');",'music hooks');
 text=once(text,'renderClock();draw();positionObjectPreview();','renderClock();draw();positionObjectPreview();syncModeAudio();','mode rendering');
 text=once(text,'state.catalogOpen=false;hideObjectPreview();if(state.running)return;','state.catalogOpen=false;state.settingsOpen=false;catalogMusic?.pause();hideObjectPreview();if(state.running){syncModeAudio();return;}','Live Mode return');
 text=once(text,"if(action==='catalog')state.catalogOpen=!state.catalogOpen;","if(action==='catalog'){state.catalogOpen=!state.catalogOpen;if(state.catalogOpen)state.settingsOpen=false;}",'Buy Mode settings close');
 text=once(text,"if(action==='settings')state.settingsOpen=!state.settingsOpen;","if(action==='settings'){state.settingsOpen=!state.settingsOpen;if(state.settingsOpen)state.catalogOpen=false;}",'Build Mode');
 text=once(text,"setAttribute('aria-pressed',String(state.running));","setAttribute('aria-pressed',String(state.running&&!isNonLiveMode()));",'Live Mode selected ring');
 text=once(text,"if(document.hidden){silence();return;}","if(document.hidden){silence();catalogMusic?.pause();return;}",'background audio');
 text=once(text,"window.addEventListener('pagehide',()=>{persist();silence();});","window.addEventListener('pagehide',()=>{persist();silence();catalogMusic?.dispose();});",'close cleanup');
 text=once(text,"Number(a.dataset.gain||1)));persist();};","Number(a.dataset.gain||1)));catalogMusic?.sync();persist();};",'music volume');
 return text;
}
export function patchHtml(text){
 if(!/id=["']sims-pomodoro-preview["']/.test(text))throw Error('This is not a recognized SimPom HTML file.');
 if(!text.includes('href="catalog-music.css?v=1"'))text=once(text,'</head>','<link rel="stylesheet" href="catalog-music.css?v=1"></head>','HTML head');
 if(!text.includes('src="catalog-music.js?v=1"')){
  const matches=[...text.matchAll(/<script\b[^>]*src=["']player\.js(?:\?[^"']*)?["'][^>]*><\/script>/g)];
  if(matches.length!==1)throw Error('Cannot recognize the installed player script. No installed code was changed.');
  text=text.replace(matches[0][0],'<script src="catalog-music.js?v=1"></script>'+matches[0][0]);
 }
 if(text.includes('</span> Durations</button>'))text=once(text,'</span> Durations</button>','</span> Build Mode</button>','Build Mode label');
 return text;
}
export function install(root){
 const htmlPath=path.join(root,'SimPom.html'),playerPath=path.join(root,'player.js');
 for(const n of['SimPom.html','player.js','catalog-music.js','catalog-music.css'])if(!fs.existsSync(path.join(root,n)))throw Error(`Missing ${n}. Extract into the existing SimPom folder first.`);
 const oldHtml=fs.readFileSync(htmlPath,'utf8'),oldPlayer=fs.readFileSync(playerPath,'utf8');
 // Validate both transforms before backing up or changing either installed file.
 const html=patchHtml(oldHtml),player=patchPlayer(oldPlayer);
 if(html===oldHtml&&player===oldPlayer){console.log('Done. Local music is already installed. Reopen SimPom.html.');return;}
 const backup=path.join(root,'_simpom-backups','music-'+Date.now());fs.mkdirSync(backup,{recursive:true});fs.copyFileSync(htmlPath,path.join(backup,'SimPom.html'));fs.copyFileSync(playerPath,path.join(backup,'player.js'));
 try{fs.writeFileSync(htmlPath,html);fs.writeFileSync(playerPath,player);}catch(error){fs.copyFileSync(path.join(backup,'SimPom.html'),htmlPath);fs.copyFileSync(path.join(backup,'player.js'),playerPath);throw error;}
 console.log('Done. Reopen SimPom.html, open Build Mode and choose Music folder.');console.log('Your layout, object data, media and saves were kept.');
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 try{install(path.resolve(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'../..')));}catch(error){console.error(error.message);process.exitCode=1;}
}
