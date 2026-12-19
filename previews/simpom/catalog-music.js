/* Local files only: no uploads, copies, IndexedDB or playlist persistence. */
(()=>{
'use strict';
function create({root,getState,announce=()=>{}}){
 const settings=root.querySelector('.sp-settings');
 settings.setAttribute('aria-label','Build Mode settings');
 const box=document.createElement('div');box.className='sp-local-music';
 const button=document.createElement('button');button.type='button';button.className='sp-local-music-choose';button.textContent='Choose folder…';button.title='Choose your local Sims Build/Buy music folder';
 const status=document.createElement('span');status.className='sp-local-music-status';status.textContent='No folder selected';status.setAttribute('role','status');
 const input=document.createElement('input');input.type='file';input.multiple=true;input.accept='audio/*';input.setAttribute('webkitdirectory','');input.hidden=true;input.setAttribute('aria-label','Choose local catalog music folder');
 box.append(button,status,input);(settings.querySelector('.sp-music-body')||settings).append(box);
 let tracks=[],queue=[],last=-1,audio=null,url='',attempt=0,blocked=false,needsGesture=false;
 const allowed=()=>(getState().catalogOpen||getState().settingsOpen)&&getState().musicEnabled!==false&&getState().sound&&!document.hidden;
 function pause(){attempt++;if(audio)audio.pause();}
 function release(){pause();if(audio){const node=audio;audio=null;node.removeAttribute('src');node.load();node.remove();}if(url){URL.revokeObjectURL(url);url='';}}
 function next(){
  if(!tracks.length||!allowed())return;
  if(!queue.length){queue=tracks.map((_,i)=>i);for(let i=queue.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[queue[i],queue[j]]=[queue[j],queue[i]];}if(queue.length>1&&queue.at(-1)===last)[queue[0],queue[queue.length-1]]=[queue.at(-1),queue[0]];}
  last=queue.pop();if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(tracks[last]);audio.src=url;audio.dataset.track=tracks[last].name;blocked=false;sync();
 }
 function sync(){
  if(audio)audio.volume=getState().volume;
  if(!allowed()){if(audio&&!audio.paused)pause();return;}
  if(!tracks.length)return;
  if(!audio){
   audio=new Audio();const node=audio;node.hidden=true;node.preload='metadata';node.dataset.channel='catalog-music';node.dataset.event='local_catalog_music';root.append(node);
   node.addEventListener('ended',()=>{if(audio===node&&allowed())next();});
   node.addEventListener('error',()=>{if(audio!==node)return;pause();blocked=true;needsGesture=false;status.textContent='Cannot play this track';announce('This music file could not play. Choose a supported MP3, OGG, WAV or FLAC folder.');});
   next();return;
  }
  if(!audio.src){next();return;}
  if(audio.ended){next();return;}
  if(!audio.paused||blocked)return;
  const ticket=++attempt,node=audio;node.play().then(()=>{if(node!==audio||!allowed())node.pause();}).catch(error=>{
   if(ticket!==attempt||node!==audio||error.name==='AbortError')return;blocked=true;needsGesture=error.name==='NotAllowedError';status.textContent=needsGesture?'Click Music to play':'Choose another folder';announce(needsGesture?'Click Music to allow local music playback.':'This music file could not play. Choose another music folder.');
  });
 }
 button.onclick=()=>{if(needsGesture&&tracks.length){needsGesture=false;blocked=false;status.textContent=tracks.length+(tracks.length===1?' track':' tracks');sync();return;}input.click();};
 input.onchange=()=>{
  const files=[...input.files].filter(f=>/\.(mp3|ogg|wav|m4a|aac|flac|opus)$/i.test(f.name));
  if(!files.length){announce('No supported audio files were found in that folder.');input.value='';return;}
  // Choosing the parent Sims Music folder includes only its Build/Buy sections.
  const buildBuy=files.filter(f=>/(^|[\\/])(build|buy)([\\/]|$)/i.test(f.webkitRelativePath||''));
  release();tracks=(buildBuy.length?buildBuy:files).sort((a,b)=>(a.webkitRelativePath||a.name).localeCompare(b.webkitRelativePath||b.name));queue=[];last=-1;blocked=false;needsGesture=false;input.value='';
  status.textContent=tracks.length+(tracks.length===1?' track':' tracks');sync();announce('Local catalog music is ready. Files stay on your PC; choose the folder again after reopening SimPom.');
 };
 function dispose(){release();tracks=[];queue=[];input.value='';status.textContent='No folder selected';}
 return{sync,pause,dispose};
}
window.SimPomCatalogMusic={create};
})();
