/* Add Automaton to the actual installed Casey; leave Crystal Ball byte-for-byte intact. */
import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import {fileURLToPath} from 'node:url';
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
export const INCLUDE='\n<!-- Automaton: independent program; Crystal Ball is unchanged. -->\n<link id="caseyAutomatonStyles" rel="stylesheet" href="/assets/apps/automaton.css?v=1">\n<script id="caseyAutomatonProgram" src="/assets/apps/automaton.js?v=1"></script>\n';
export function patchHtml(source){
 if(/id=["']caseyAutomatonProgram["']/.test(source)){if(source.includes(INCLUDE))return source;throw Error('A different Automaton integration needs reconciliation. No files changed.');}
 for(const id of ['screen','icons','taskbar','tray','startB','drop'])if(!new RegExp('id=["\x27]'+id+'["\x27]').test(source))throw Error('The installed Casey desktop was not recognized. No files changed.');
 const end=source.toLowerCase().lastIndexOf('</body>');if(end<0)throw Error('The installed HTML ending was not recognized. No files changed.');
 return source.slice(0,end)+INCLUDE+source.slice(end);
}
export function install(root,{failAfterWrites=Infinity}={}){
 const payload=path.join(root,'updates/automaton-v1'),config=JSON.parse(fs.readFileSync(path.join(payload,'install.json'),'utf8')),writes=new Map();
 for(const f of config.shared){
  if(!/^assets\/(?:fonts|data|audio)\/[a-f0-9]{24}\.(?:woff|gz|mp3)$/.test(f.path))throw Error('Invalid shared media path. No files changed.');
  const p=path.join(root,f.path);if(!fs.existsSync(p)||hash(fs.readFileSync(p))!==f.sha256)throw Error('A shared Crystal Ball font, lettering or sound asset is missing or differs: '+f.path+'. No files changed.');
 }
 const htmlPath=path.join(root,'Caseys-Room-with-Mood-Ring.html'),html=patchHtml(fs.readFileSync(htmlPath,'utf8'));writes.set(htmlPath,Buffer.from(html));
 const manifestPath=path.join(root,'assets/manifest.json'),manifest=JSON.parse(fs.readFileSync(manifestPath,'utf8'));if(!Array.isArray(manifest.assets))throw Error('The installed media manifest was not recognized. No files changed.');
 for(const f of config.files){
  if(!/^assets\/(?:images\/[a-f0-9]{24}\.png|audio\/[a-f0-9]{24}\.mp3)$/.test(f.path)&&!['assets/apps/automaton.js','assets/apps/automaton.css'].includes(f.path))throw Error('Invalid update path. No files changed.');
  const b=fs.readFileSync(path.join(payload,f.path));if(hash(b)!==f.sha256||b.length!==f.bytes)throw Error('Incomplete update download. No files changed.');
  const target=path.join(root,f.path);if(fs.existsSync(target)){if(hash(fs.readFileSync(target))!==f.sha256)throw Error('Different Automaton code or media already exists. No files changed.');}else writes.set(target,b);
  if(f.mime){const entries=manifest.assets.filter(a=>a.path===f.path);if(entries.length>1||entries.some(a=>a.sha256!==f.sha256||a.bytes!==f.bytes))throw Error('Conflicting media record. No files changed.');if(!entries.length)manifest.assets.push(f);}
  else{manifest.apps||=[];if(!manifest.apps.includes(f.path))manifest.apps.push(f.path);}
 }
 manifest.htmlSha256=hash(Buffer.from(html));manifest.htmlBytes=Buffer.byteLength(html);
 if(JSON.stringify(manifest)!==JSON.stringify(JSON.parse(fs.readFileSync(manifestPath,'utf8'))))writes.set(manifestPath,Buffer.from(JSON.stringify(manifest,null,2)+'\n'));
 const changes=[...writes].filter(([p,b])=>!fs.existsSync(p)||!fs.readFileSync(p).equals(b));if(!changes.length){console.log('Done. Automaton is already installed. Crystal Ball is unchanged.');return;}
 const parent=path.join(root,'_migration-backups');fs.mkdirSync(parent,{recursive:true});const backup=fs.mkdtempSync(path.join(parent,'automaton-')),old=new Map();
 for(const[p]of changes){const b=fs.existsSync(p)?fs.readFileSync(p):null;old.set(p,b);if(b){const dest=path.join(backup,path.relative(root,p));fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,b);}}
 let count=0;try{for(const[p,b]of changes){fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,b);if(++count>=failAfterWrites)throw Error('Simulated write failure.');}}
 catch(error){for(const[p,b]of old)if(b)fs.writeFileSync(p,b);else fs.rmSync(p,{force:true});throw Error(error.message+' Original files were restored.');}
 console.log('Done. Reload Casey. Automaton is a new desktop program; Crystal Ball remains available.');console.log('Previous HTML and manifest: '+backup);
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{install(path.resolve(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'../..')));}catch(error){console.error(error.message);process.exitCode=1;}}
