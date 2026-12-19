/* Casey's Room asset loading. No save keys or storage access. */
(()=>{
 'use strict';if(window.CaseyAssets)return;
 const prefix='CASEY-ASSET:';
 function reference(input){
  if(typeof input==='string'){
   if(input.startsWith('/assets/'))return input.split('#')[0];
   if(input.startsWith('data:'))return input;
   try{const text=atob(input);if(text.startsWith(prefix)&&text.slice(prefix.length).startsWith('/assets/'))return text.slice(prefix.length);}catch{}
   return null;
  }
  try{const bytes=input instanceof ArrayBuffer?new Uint8Array(input):ArrayBuffer.isView(input)?new Uint8Array(input.buffer,input.byteOffset,input.byteLength):null;if(!bytes||bytes.length>4096)return null;const text=new TextDecoder().decode(bytes);return text.startsWith(prefix)&&text.slice(prefix.length).startsWith('/assets/')?text.slice(prefix.length):null;}catch{return null;}
 }
 async function arrayBuffer(source){const url=reference(source);if(!url)throw new Error('Unrecognized Casey asset reference');const response=await fetch(url,{credentials:'same-origin'});if(!response.ok)throw new Error('Could not load '+url+' (HTTP '+response.status+')');return response.arrayBuffer();}
 window.CaseyAssets=Object.freeze({arrayBuffer});
 // Older apps pass base64-decoded bytes to Web Audio. Recognize a short file
 // reference instead and fetch on demand; genuine audio buffers stay unchanged.
 const proto=window.BaseAudioContext?.prototype;
 if(proto){const native=proto.decodeAudioData;proto.decodeAudioData=function(input,success,failure){const url=reference(input);if(!url)return native.apply(this,arguments);return arrayBuffer(url).then(bytes=>native.call(this,bytes)).then(buffer=>{if(typeof success==='function')success(buffer);return buffer;},error=>{if(typeof failure==='function'){failure(error);return;}throw error;});};}
})();

/* BEGIN CASEY LARA MODULE LOADER v1 */
(()=>{function load(){if(window!==window.top||!document.getElementById('screen')||document.getElementById('caseyLaraModule'))return;const css=document.createElement('link');css.rel='stylesheet';css.href='/assets/apps/lara-pet.css';css.id='caseyLaraStyles';document.head.append(css);const script=document.createElement('script');script.src='/assets/apps/lara-pet.js';script.id='caseyLaraModule';document.head.append(script);}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',load,{once:true});else load();})();
/* END CASEY LARA MODULE LOADER v1 */

/* BEGIN CASEY CORK BOARD MODULE LOADER v1 */
(()=>{function load(){if(window!==window.top||!document.getElementById('screen')||document.getElementById('caseyCorkBoardModule'))return;const css=document.createElement('link');css.rel='stylesheet';css.href='/assets/apps/corkboard.css';css.id='caseyCorkBoardStyles';document.head.append(css);const script=document.createElement('script');script.src='/assets/apps/corkboard.js';script.id='caseyCorkBoardModule';document.head.append(script);}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',load,{once:true});else load();})();
/* END CASEY CORK BOARD MODULE LOADER v1 */

/* BEGIN CASEY GRATITUDE FARM MODULE LOADER v1 */
(()=>{function load(){if(window!==window.top||!document.getElementById('screen')||document.getElementById('caseyGratitudeFarmModule'))return;const css=document.createElement('link');css.rel='stylesheet';css.href='/assets/apps/gratitude-farm-host.css';css.id='caseyGratitudeFarmStyles';document.head.append(css);const script=document.createElement('script');script.src='/assets/apps/gratitude-farm-host.js';script.id='caseyGratitudeFarmModule';document.head.append(script);}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',load,{once:true});else load();})();
/* END CASEY GRATITUDE FARM MODULE LOADER v1 */

/* BEGIN CASEY PENNY LIBRARY MODULE LOADER v1 */
(()=>{function load(){if(window!==window.top||!document.getElementById('screen')||document.getElementById('caseyPennyLibraryModule'))return;const script=document.createElement('script');script.src='/assets/apps/penny-library/assets/host/penny-library-host.js?v=1';script.id='caseyPennyLibraryModule';document.head.append(script);}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',load,{once:true});else load();})();
/* END CASEY PENNY LIBRARY MODULE LOADER v1 */
