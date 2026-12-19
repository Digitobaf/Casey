/* Remember one user-selected music directory; serve only indexed audio in that directory. */
import {readFile,writeFile,mkdir,rename,realpath,stat,readdir,open} from 'node:fs/promises';
import path from 'node:path';
import {randomBytes,createHmac,timingSafeEqual} from 'node:crypto';
import {spawn} from 'node:child_process';
const PREFIX='/api/simpom-music',types={'.mp3':'audio/mpeg','.ogg':'audio/ogg','.wav':'audio/wav','.m4a':'audio/mp4','.aac':'audio/aac','.flac':'audio/flac','.opus':'audio/ogg'};
const inside=(base,file)=>{const rel=path.relative(base,file);return !!rel&&!rel.startsWith('..'+path.sep)&&rel!=='..'&&!path.isAbsolute(rel);};
function reply(res,status,value){res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','Cross-Origin-Resource-Policy':'same-origin','Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff'});res.end(JSON.stringify(value));}
export async function chooseWindowsMusicFolder(initial=''){
 if(process.platform!=='win32')throw Error('The native music folder picker requires the Windows Casey launcher.');
 const script=`Add-Type -AssemblyName System.Windows.Forms
[Console]::InputEncoding=[Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
$initial=[Console]::In.ReadToEnd()
$owner=New-Object System.Windows.Forms.Form
$owner.ShowInTaskbar=$false; $owner.TopMost=$true; $owner.Opacity=0
$picker=New-Object System.Windows.Forms.FolderBrowserDialog
$picker.Description='Choose SimPom Build/Buy music. This folder will be remembered on this PC.'
$picker.ShowNewFolderButton=$false
if($initial -and (Test-Path -LiteralPath $initial -PathType Container)){$picker.SelectedPath=$initial}
try{$owner.Show(); if($picker.ShowDialog($owner) -eq [System.Windows.Forms.DialogResult]::OK){[Console]::WriteLine($picker.SelectedPath)}}finally{$picker.Dispose();$owner.Dispose()}`;
 return new Promise((resolve,reject)=>{const child=spawn('powershell.exe',['-NoProfile','-STA','-Command',script],{windowsHide:true,stdio:['pipe','pipe','pipe']});let output='';child.stdout.setEncoding('utf8');child.stdout.on('data',s=>{output+=s;});child.stderr.resume();child.once('error',()=>reject(Error('The music folder picker could not open.')));child.once('close',code=>code===0?resolve(output.trim()||null):reject(Error('The music folder picker could not open.')));child.stdin.on('error',()=>{});child.stdin.end(initial);});
}
export function createSimPomMusic({htmlPath,token,chooseFolder=chooseWindowsMusicFolder}){
 const root=path.dirname(htmlPath),configPath=path.join(root,'aim-local','.aim-runtime','simpom-music.json'),secret=randomBytes(32),expected=Buffer.from(token);let folder='',loaded=false,loadingConfig=null,selecting=null,files=new Map();
 async function config(){if(loaded)return;if(!loadingConfig)loadingConfig=(async()=>{try{const saved=JSON.parse(await readFile(configPath,'utf8'));if(saved.version===1&&typeof saved.folder==='string'&&path.isAbsolute(saved.folder))folder=saved.folder;}catch{}loaded=true;})();await loadingConfig;}
 async function list(){
  await config();if(!folder){files.clear();return{configured:false,available:false,tracks:[]};}
  const selected=folder;let base;
  try{base=await realpath(selected);if(!(await stat(base)).isDirectory())throw Error();}catch{if(selected!==folder)return list();files.clear();return{configured:true,available:false,folderName:path.basename(selected),tracks:[]};}
  const found=[];let entriesSeen=0;
  async function walk(dir,depth=0){if(depth>32||entriesSeen>100000||found.length>=10000)return;let entries;try{entries=await readdir(dir,{withFileTypes:true});}catch{return;}
   for(const entry of entries){if(++entriesSeen>100000||found.length>=10000)break;if(entry.name.startsWith('.')||entry.isSymbolicLink())continue;const candidate=path.join(dir,entry.name);let full;try{full=await realpath(candidate);}catch{continue;}if(!inside(base,full))continue;
    if(entry.isDirectory())await walk(full,depth+1);else if(entry.isFile()&&Object.hasOwn(types,path.extname(entry.name).toLowerCase()))found.push({full,relative:path.relative(base,candidate),name:entry.name,type:types[path.extname(entry.name).toLowerCase()]});
   }
  }
  await walk(base);if(selected!==folder)return list();const categorized=found.filter(f=>/(^|[\\/])(build|buy)([\\/]|$)/i.test(f.relative)),chosen=(categorized.length?categorized:found).sort((a,b)=>a.relative.localeCompare(b.relative));const index=new Map(),tracks=[];
  for(const f of chosen){const id=createHmac('sha256',secret).update(f.full).digest('hex');index.set(id,{file:f.full,base,type:f.type});tracks.push({id,name:f.name,url:PREFIX+'/audio/'+id});}
  files=index;return{configured:true,available:true,folderName:path.basename(base),tracks};
 }
 async function select(){
  await config();if(selecting)return selecting;selecting=(async()=>{const chosen=await chooseFolder(folder);if(!chosen)return{...await list(),cancelled:true};const full=await realpath(chosen);if(!(await stat(full)).isDirectory())throw Error('Choose a music folder.');const dir=path.dirname(configPath);await mkdir(dir,{recursive:true,mode:0o700});const temp=configPath+'.'+randomBytes(8).toString('hex')+'.tmp';await writeFile(temp,JSON.stringify({version:1,folder:full})+'\n',{mode:0o600});await rename(temp,configPath);folder=full;return list();})();try{return await selecting;}finally{selecting=null;}
 }
 async function stream(req,res,id){
  const record=files.get(id);if(!record){reply(res,404,{error:'Music track unavailable. Reopen SimPom to refresh the folder.'});return;}
  let handle;try{const full=await realpath(record.file);if(!inside(record.base,full)){reply(res,403,{error:'Music track unavailable.'});return;}handle=await open(full,'r');const info=await handle.stat();if(!info.isFile()){await handle.close();reply(res,404,{error:'Music track unavailable.'});return;}
   let start=0,end=info.size-1,status=200;const headers={'Content-Type':record.type,'Content-Length':info.size,'Accept-Ranges':'bytes','Cache-Control':'no-store','Cross-Origin-Resource-Policy':'same-origin','Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff'};
   if(req.headers.range){const m=/^bytes=(\d*)-(\d*)$/.exec(req.headers.range);if(!m||(!m[1]&&!m[2])){await handle.close();res.setHeader('Content-Range','bytes */'+info.size);reply(res,416,{error:'Invalid music range.'});return;}start=m[1]?Number(m[1]):Math.max(0,info.size-Number(m[2]));if(m[1]&&m[2])end=Math.min(end,Number(m[2]));if(!Number.isSafeInteger(start)||!Number.isSafeInteger(end)||start>end||start>=info.size){await handle.close();res.setHeader('Content-Range','bytes */'+info.size);reply(res,416,{error:'Invalid music range.'});return;}status=206;headers['Content-Range']=`bytes ${start}-${end}/${info.size}`;}
   headers['Content-Length']=Math.max(0,end-start+1);res.writeHead(status,headers);if(req.method==='HEAD'||!info.size){await handle.close();res.end();return;}const source=handle.createReadStream({start,end});res.once('close',()=>source.destroy());source.once('error',()=>res.destroy());source.pipe(res);
  }catch{try{await handle?.close();}catch{}if(!res.headersSent)reply(res,404,{error:'Music track unavailable.'});else res.destroy();}
 }
 return async function serveSimPomMusic(req,res){
  const raw=(req.url||'').split('?')[0];if(!raw.startsWith(PREFIX+'/'))return false;
  // No cross-origin requests or arbitrary filesystem paths are accepted by this route.
  const host=req.headers.host||'',origin=req.headers.origin,site=req.headers['sec-fetch-site'];if(!/^127\.0\.0\.1:\d+$/.test(host)||(origin&&origin!=='http://'+host)||(site&&site!=='same-origin'&&site!=='none')){reply(res,403,{error:'Open music through Casey.'});return true;}
  const audio=/^\/api\/simpom-music\/audio\/([a-f0-9]{64})$/.exec(raw);
  if(audio){if(!['GET','HEAD'].includes(req.method)){reply(res,405,{error:'Method unavailable.'});return true;}await stream(req,res,audio[1]);return true;}
  const supplied=Buffer.from(String(req.headers.authorization||'').replace(/^Bearer /,''));if(supplied.length!==expected.length||!timingSafeEqual(supplied,expected)){reply(res,401,{error:'Restart Start AIM and reload Casey to reconnect music.'});return true;}
  try{if(raw===PREFIX+'/library'&&req.method==='GET')reply(res,200,await list());else if(raw===PREFIX+'/folder'&&req.method==='POST')reply(res,200,await select());else reply(res,404,{error:'Music request unavailable.'});}catch{reply(res,503,{error:'The music folder could not be opened. Choose a folder that is available on this PC.'});}return true;
 };
}
