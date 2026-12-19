/* Music stays in its folder. Casey remembers only the selected directory path. */
(()=>{
'use strict';
function create({root,getState,announce=()=>{}}){
 const settings=root.querySelector('.sp-settings');settings.setAttribute('aria-label','Build Mode settings');
 const box=document.createElement('div');box.className='sp-local-music';
 const button=document.createElement('button');button.type='button';button.className='sp-local-music-choose';button.textContent='Music…';button.title='Choose your music folder; Casey remembers it on this PC';
 const status=document.createElement('span');status.className='sp-local-music-status';status.textContent='No folder selected';status.setAttribute('role','status');
 const input=document.createElement('input');input.type='file';input.multiple=true;input.accept='audio/*';input.setAttribute('webkitdirectory','');input.hidden=true;input.setAttribute('aria-label','Choose local catalog music folder');
 box.append(button,status,input);(settings.querySelector('.sp-music-body')||settings).append(box);
 root.querySelector('.sp-native-fastest')?.remove();
 const nextButton=document.createElement('button');nextButton.type='button';nextButton.className='sp-native-next-track';nextButton.setAttribute('aria-label','Next music track');nextButton.title='Next Build/Buy music track';nextButton.disabled=true;root.querySelector('.sp-actions').append(nextButton);
 let tracks=[],queue=[],last=-1,audio=null,url='',attempt=0,blocked=false,needsGesture=false,disposed=false,libraryEpoch=0;
 const allowed=()=>(getState().catalogOpen||getState().settingsOpen)&&getState().musicEnabled!==false&&getState().sound&&!disposed;
 const count=()=>tracks.length+(tracks.length===1?' track':' tracks');
 function token(){try{const value=sessionStorage.getItem('caseysAIM:localSession:v1');return /^[a-f0-9]{64}$/.test(value||'')?value:null;}catch{return null;}}
 async function request(route,method='GET'){
  const session=token();if(!session)throw Error('Open Casey through Start AIM to remember music folders.');
  let response;try{response=await fetch('/api/simpom-music/'+route,{method,headers:{Authorization:'Bearer '+session},cache:'no-store'});}catch{const error=Error('Restart Start AIM and reload Casey to reconnect remembered music.');error.reconnect=true;throw error;}
  let data;try{data=await response.json();}catch{}
  if(!response.ok){const reconnect=response.status===401||response.status===404,error=Error(reconnect?'Restart Start AIM and reload Casey to reconnect remembered music.':typeof data?.error==='string'?data.error:data?.error?.message||'The music folder could not be opened.');error.reconnect=reconnect;throw error;}return data;
 }
 function pause(){attempt++;if(audio)audio.pause();}
 function releaseUrl(){if(url.startsWith('blob:'))URL.revokeObjectURL(url);url='';}
 function release(){pause();if(audio){const node=audio;audio=null;node.removeAttribute('src');node.load();node.remove();}releaseUrl();}
 function next(){
  if(!tracks.length||!allowed())return;
  if(!queue.length){queue=tracks.map((_,i)=>i);for(let i=queue.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[queue[i],queue[j]]=[queue[j],queue[i]];}if(queue.length>1&&queue.at(-1)===last)[queue[0],queue[queue.length-1]]=[queue.at(-1),queue[0]];}
  last=queue.pop();releaseUrl();const track=tracks[last];url=track.url||URL.createObjectURL(track);audio.src=url;audio.dataset.track=track.name;blocked=false;sync();
 }
 function sync(){
  nextButton.disabled=!tracks.length||!allowed();if(audio)audio.volume=getState().volume;
  if(!allowed()){if(audio&&!audio.paused)pause();return;}if(!tracks.length)return;
  if(!audio){
   audio=new Audio();const node=audio;node.hidden=true;node.preload='metadata';node.dataset.channel='catalog-music';node.dataset.event='local_catalog_music';root.append(node);
   node.addEventListener('ended',()=>{if(audio===node&&allowed())next();});
   node.addEventListener('error',()=>{if(audio!==node)return;pause();blocked=true;needsGesture=false;status.textContent='Track unavailable';announce('This music track could not play. Click Music to choose an available folder.');});next();return;
  }
  if(!audio.src){next();return;}if(audio.ended){next();return;}if(!audio.paused||blocked)return;
  const ticket=++attempt,node=audio;node.play().then(()=>{if(node!==audio||!allowed())node.pause();}).catch(error=>{
   if(ticket!==attempt||node!==audio||error.name==='AbortError')return;blocked=true;needsGesture=error.name==='NotAllowedError';status.textContent=needsGesture?'Click Music to play':'Choose another folder';announce(needsGesture?'Click Music to allow local music playback.':'This music file could not play. Choose another folder.');
  });
 }
 function replace(values){release();tracks=values;queue=[];last=-1;blocked=false;needsGesture=false;status.textContent=count();sync();}
 function remembered(data){
  if(disposed)return;
  const values=(data.tracks||[]).filter(t=>typeof t.name==='string'&&/^\/api\/simpom-music\/audio\/[a-f0-9]{64}$/.test(t.url||''));replace(values);
  if(data.folderName)button.title='Music folder: '+data.folderName+'. Click to change it.';
  if(data.configured&&!data.available){status.textContent='Folder unavailable';announce('The remembered music folder is unavailable. Click Music to choose another folder.');}
  else if(data.configured&&!tracks.length){status.textContent='No music files';announce('No supported music files were found in the selected folder.');}
  else if(!data.configured)status.textContent='No folder selected';
 }
 button.onclick=async()=>{
  if(needsGesture&&tracks.length){needsGesture=false;blocked=false;status.textContent=count();sync();return;}
  if(!token()){input.click();return;}
  const epoch=++libraryEpoch;button.disabled=true;
  try{const data=await request('folder','POST');if(disposed||epoch!==libraryEpoch||data.cancelled)return;remembered(data);if(tracks.length)announce('Music folder remembered. Your music stays in that folder.');}
  catch(error){if(!disposed){status.textContent=error.reconnect?'Restart Casey':'Folder unavailable';announce(error.message);}}
  finally{button.disabled=false;}
 };
 // Legacy/file-only fallback; integrated Firefox uses the remembered local helper.
 input.onchange=()=>{
  libraryEpoch++;const files=[...input.files].filter(f=>/\.(mp3|ogg|wav|m4a|aac|flac|opus)$/i.test(f.name));if(!files.length){announce('No supported audio files were found in that folder.');input.value='';return;}
  const buildBuy=files.filter(f=>/(^|[\\/])(build|buy)([\\/]|$)/i.test(f.webkitRelativePath||''));replace((buildBuy.length?buildBuy:files).sort((a,b)=>(a.webkitRelativePath||a.name).localeCompare(b.webkitRelativePath||b.name)));input.value='';announce('Local music is ready for this session.');
 };
 nextButton.onclick=()=>{if(!tracks.length||!allowed())return;pause();needsGesture=false;status.textContent=count();if(!audio){sync();return;}next();announce('Next music track: '+tracks[last].name);};
 function dispose(){disposed=true;libraryEpoch++;release();tracks=[];queue=[];input.value='';nextButton.disabled=true;status.textContent='No folder selected';}
 if(token()){const epoch=libraryEpoch;request('library').then(data=>{if(!disposed&&epoch===libraryEpoch)remembered(data);}).catch(error=>{if(!disposed&&epoch===libraryEpoch)announce(error.message);});}
 return{sync,pause,dispose};
}
window.SimPomCatalogMusic={create};
})();
