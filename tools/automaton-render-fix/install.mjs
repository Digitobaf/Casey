/* Repair Automaton's tent source/alpha and scope smooth display to this app. */
import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import {spawnSync} from 'node:child_process';import {fileURLToPath} from 'node:url';
export const CSS='\n/* Automaton full-resolution rendering v1 */\n#caseyAutomaton canvas,#caseyAutomaton img{image-rendering:auto}\n';
function replaceOnce(source,before,after){if(source.includes(after))return source;if(source.split(before).length!==2)throw Error('The installed Automaton rendering code needs reconciliation. No files changed.');return source.replace(before,after);}
const SOUND_HELPERS=` /* Automaton coin-drop sound v1 */
 let coinSound=null;
 function prepareCoinSound(){if(coinSound)return;coinSound=new Audio(MEDIA.coin_sound);coinSound.preload='auto';coinSound.volume=.65;coinSound.loop=false;coinSound.hidden=true;coinSound.dataset.event='automaton_coin_drop';root.append(coinSound);coinSound.load();}
 function playCoinSound(){if(!active())return;prepareCoinSound();try{coinSound.currentTime=0;const playing=coinSound.play();if(playing?.catch)playing.catch(()=>{});}catch(_){} }
 function stopCoinSound(){if(!coinSound)return;coinSound.pause();try{coinSound.currentTime=0;}catch(_){} }
`;
const FINISH="  function finish(){stopDeposit();root.dataset.coinState='idle';h.ask();coin.disabled=true;}";
export const JS_PATCHES=[
 ['tent.src=MEDIA.icon;','tent.src=MEDIA.tent;'],
 ['data.data[i+3]=Math.min(255,Math.max(0,(value-3)*17));','data.data[i+3]=Math.round(data.data[i+3]*Math.min(255,Math.max(0,(value-3)*17))/255);'],
 [' function deposit(){\n',SOUND_HELPERS+' function deposit(){\n'],
 [FINISH,"  prepareCoinSound();let coinClinkPlayed=false;const coinClink=()=>{if(!coinClinkPlayed){coinClinkPlayed=true;playCoinSound();}};\n"+FINISH],
 ['if(!duration){finish();return;}','if(!duration){coinClink();finish();return;}'],
 ['if(t>=.42){fallCtx.beginPath();','if(t>=.42){coinClink();fallCtx.beginPath();'],
 ['if(!active()){hideMenu();','if(!active()){stopCoinSound();hideMenu();'],
 ["window.addEventListener('pagehide',()=>{clearTimeout(timer);stopDeposit();});","window.addEventListener('pagehide',()=>{clearTimeout(timer);stopDeposit();stopCoinSound();});"],
];
export function patchJS(source,config){
 let out=source;for(const[a,b]of JS_PATCHES)out=replaceOnce(out,a,b);
 const match=out.match(/^const MEDIA=(\{[^\r\n]+\});$/m);if(!match)throw Error('The Automaton artwork configuration was not recognized. No files changed.');
 let meta=match[1];
 for(const key of ['icon','coin_sound']){
  const re=new RegExp('("'+key+'"\\s*:\\s*)"(?:\\\\.|[^"\\\\])*"','g'),matches=[...meta.matchAll(re)];
  if(matches.length>1)throw Error('Duplicate Automaton media fields. No files changed.');
  if(matches.length)meta=meta.replace(re,(_,prefix)=>prefix+JSON.stringify(config[key]));
  else meta=meta.slice(0,-1)+','+JSON.stringify(key)+':'+JSON.stringify(config[key])+'}';
 }
 return out.replace(match[1],meta);
}
export function install(root,{failAfterWrites=Infinity}={}){
 const payload=path.join(root,'updates/automaton-render-fix-v1'),config=JSON.parse(fs.readFileSync(path.join(payload,'update.json'),'utf8'));
 const jsPath=path.join(root,'assets/apps/automaton.js'),cssPath=path.join(root,'assets/apps/automaton.css'),beforeJS=fs.readFileSync(jsPath,'utf8'),beforeCSS=fs.readFileSync(cssPath,'utf8');
 const match=beforeJS.match(/^const MEDIA=(\{[^\r\n]+\});$/m);if(!match)throw Error('The Automaton artwork configuration was not recognized. No files changed.');
 const media=JSON.parse(match[1]);if(!/^\/assets\/images\/[a-f0-9]{24}\.png$/.test(media.tent)||media.tent===media.icon)throw Error('The full-size tent reference is missing. No files changed.');
 const artwork=fs.readFileSync(path.join(root,media.tent.slice(1))),sha=crypto.createHash('sha256').update(artwork).digest('hex');
 if(artwork.length<24||artwork.subarray(0,8).toString('hex')!=='89504e470d0a1a0a'||artwork.readUInt32BE(16)<512||artwork.readUInt32BE(20)<512||!sha.startsWith(path.basename(media.tent,'.png')))throw Error('The full-resolution tent image is missing or differs. No files changed.');
 const afterJS=patchJS(beforeJS,config);let afterCSS=beforeCSS;
 if(!beforeCSS.includes(CSS)){if(beforeCSS.includes('Automaton full-resolution rendering v1'))throw Error('A different display fix is already present. No files changed.');afterCSS+=CSS;}
 const check=spawnSync(process.execPath,['--input-type=commonjs','--check'],{input:afterJS,encoding:'utf8',windowsHide:true});if(check.error||check.status!==0)throw Error('The patched Automaton failed its syntax check. No files changed.');
 const writes=new Map([[jsPath,Buffer.from(afterJS)],[cssPath,Buffer.from(afterCSS)]]),manifestPath=path.join(root,'assets/manifest.json'),manifestBefore=fs.readFileSync(manifestPath,'utf8'),manifest=JSON.parse(manifestBefore);if(!Array.isArray(manifest.assets))throw Error('The media manifest was not recognized. No files changed.');
 if(!Array.isArray(config.media)||config.media.length!==2)throw Error('Incomplete update media list. No files changed.');
 for(const f of config.media){
  if(!/^assets\/(?:images\/[a-f0-9]{24}\.png|audio\/[a-f0-9]{24}\.mp3)$/.test(f.path))throw Error('Invalid media path. No files changed.');
  const b=fs.readFileSync(path.join(payload,f.path));if(b.length!==f.bytes||crypto.createHash('sha256').update(b).digest('hex')!==f.sha256)throw Error('Incomplete update media. No files changed.');
  const p=path.join(root,f.path);if(fs.existsSync(p)){if(!fs.readFileSync(p).equals(b))throw Error('Existing hash-named media differs. No files changed.');}else writes.set(p,b);
  const entries=manifest.assets.filter(a=>a.path===f.path);if(entries.length>1||entries.some(a=>a.sha256!==f.sha256||a.bytes!==f.bytes))throw Error('Conflicting media record. No files changed.');if(!entries.length)manifest.assets.push(f);
 }
 for(const name of [config.icon,config.coin_sound])if(!config.media.some(f=>'/'+f.path===name))throw Error('Incomplete media references. No files changed.');
 if(JSON.stringify(manifest)!==JSON.stringify(JSON.parse(manifestBefore)))writes.set(manifestPath,Buffer.from(JSON.stringify(manifest,null,2)+'\n'));
 const changes=[...writes].filter(([p,b])=>!fs.existsSync(p)||!fs.readFileSync(p).equals(b));if(!changes.length){console.log('Done. The Automaton display, coin icon and sound update is already installed.');return;}
 const parent=path.join(root,'_migration-backups');fs.mkdirSync(parent,{recursive:true});const backup=fs.mkdtempSync(path.join(parent,'automaton-display-'));
 const old=new Map();for(const[p]of changes){const b=fs.existsSync(p)?fs.readFileSync(p):null;old.set(p,b);if(b){const dest=path.join(backup,path.relative(root,p));fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,b);}}
 let count=0;try{for(const[p,b]of changes){fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,b);if(++count>=failAfterWrites)throw Error('Simulated write failure.');}}
 catch(error){for(const[p,b]of old)if(b)fs.writeFileSync(p,b);else fs.rmSync(p,{force:true});throw Error(error.message+' Original files were restored.');}
 console.log('Done. Reload Casey and reopen Automaton. The tent is fixed, the icon is the coin, and coin drops play the supplied clink.');console.log('Previous files: '+backup);
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{install(path.resolve(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'../..')));}catch(error){console.error(error.message);process.exitCode=1;}}
