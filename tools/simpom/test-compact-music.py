import sys

"""Real local-folder playback, mode separation and no browser music persistence."""
import json,wave,struct,math,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
from app_support import configure
app,out,url,chromium=configure();music=out/'Music';errors=[]
for folder,freq in [('Build',440),('Buy',660),('Neighborhood',880)]:
 d=music/folder;d.mkdir(parents=True,exist_ok=True)
 with wave.open(str(d/(folder+'.wav')),'wb')as f:
  f.setnchannels(1);f.setsampwidth(2);f.setframerate(22050);f.writeframes(b''.join(struct.pack('<h',int(math.sin(i/22050*freq*2*math.pi)*1200))for i in range(22050)))
original={str(p):hashlib.sha256(p.read_bytes()).hexdigest()for p in music.rglob('*.wav')}
with sync_playwright()as p:
 browser=p.chromium.launch(executable_path=chromium,args=['--no-sandbox','--disable-dev-shm-usage']);page=browser.new_page(viewport={'width':1000,'height':850});page.on('pageerror',lambda e:errors.append(str(e)));requests=[];page.on('request',lambda r:requests.append(r.url))
 page.add_init_script('''window.audioLog=[];window.blobUrls=new Set();const create=URL.createObjectURL.bind(URL),revoke=URL.revokeObjectURL.bind(URL);URL.createObjectURL=value=>{const u=create(value);blobUrls.add(u);return u;};URL.revokeObjectURL=u=>{blobUrls.delete(u);return revoke(u);};const play=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){audioLog.push({channel:this.dataset.channel,event:this.dataset.event,track:this.dataset.track});return play.call(this);};''')
 page.goto(url+'/SimPom.html');page.wait_for_function('!document.querySelector("[data-action=start]").disabled');assert page.locator('.sp-local-music-choose').count()==1
 page.click('.sp-build');page.locator('.sp-local-music input').set_input_files(str(music));page.wait_for_function('document.querySelector("audio[data-channel=catalog-music]")?.currentTime>.1');assert page.locator('.sp-local-music-status').inner_text()=='2 tracks';page.wait_for_timeout(2200);log=page.evaluate('audioLog.filter(e=>e.channel==="catalog-music")');assert len(log)>=3 and set(e['track']for e in log)=={'Build.wav','Buy.wav'};assert all(a['track']!=b['track']for a,b in zip(log,log[1:]));assert page.evaluate('blobUrls.size')==1
 page.locator('.sp-music-enabled').uncheck();assert page.locator('audio[data-channel=catalog-music]').evaluate('a=>a.paused');page.locator('.sp-music-enabled').check();page.wait_for_function('document.querySelector("audio[data-channel=catalog-music]")?.paused===false');page.fill('[data-duration=focus]','2');page.locator('[data-duration=focus]').dispatch_event('change');page.fill('[data-duration=break]','17');page.locator('[data-duration=break]').dispatch_event('change');
 def pick(name):
  if not page.locator('.sp-catalog').is_visible():page.click('[data-action=catalog]')
  page.fill('.sp-search',name);page.locator('.sp-tile').click();page.wait_for_function('!document.querySelector("[data-action=start]").disabled')
 pick('XLR8R');assert page.locator('audio[data-event=foodproc_srun]').count()==0;page.click('[data-action=start]');page.wait_for_function('document.querySelector("audio[data-event=foodproc_srun]")?.currentTime>.1');assert page.locator('audio[data-channel=catalog-music]').evaluate('a=>a.paused');page.wait_for_timeout(1200)
 page.click('[data-action=catalog]');page.wait_for_function('document.querySelector("audio[data-channel=catalog-music]")?.paused===false');assert page.locator('audio[data-event=foodproc_srun]').count()==0;page.wait_for_timeout(1200);assert page.locator('audio[data-event=foodproc_srun]').count()==0
 # A changed item waits for Live Mode even after its purchase cue ends.
 pick('Trottco');assert page.locator('.sp-canvas').get_attribute('data-activity')=='idle';assert page.locator('audio[data-channel=ambient]').count()==0;page.click('[data-action=start]');page.wait_for_function('document.querySelector("audio[data-event=tv_cartoon_cheap]")?.currentTime>.1');assert page.locator('audio[data-channel=catalog-music]').evaluate('a=>a.paused');assert page.locator('.sp-clock').inner_text()!='02:00'
 page.click('[data-action=catalog]');assert page.locator('audio[data-playlist=true]').count()==0;page.wait_for_timeout(200);assert page.locator('audio[data-channel=catalog-music]').evaluate('a=>!a.paused')
 page.click('.sp-build');page.click('[data-action=sound]');assert page.locator('audio[data-channel=catalog-music]').evaluate('a=>a.paused');page.click('[data-action=sound]');page.wait_for_function('document.querySelector("audio[data-channel=catalog-music]")?.paused===false');page.locator('.sp-volume').fill('0.25');page.locator('.sp-volume').dispatch_event('input');assert page.locator('audio[data-channel=catalog-music]').evaluate('a=>a.volume')==.25
 page.evaluate('window.fakeHidden=true;Object.defineProperty(document,"hidden",{configurable:true,get:()=>fakeHidden});document.dispatchEvent(new Event("visibilitychange"))');assert page.locator('audio[data-channel=catalog-music]').evaluate('a=>a.paused');page.evaluate('fakeHidden=false;document.dispatchEvent(new Event("visibilitychange"))');page.wait_for_function('document.querySelector("audio[data-channel=catalog-music]")?.paused===false')
 # Folder replacement releases the old URL and cannot leave stale playback behind.
 page.locator('.sp-local-music input').set_input_files(str(music/'Build'));page.wait_for_function('document.querySelector("audio[data-channel=catalog-music]")?.currentTime>.1');assert page.locator('.sp-local-music-status').inner_text()=='1 track';assert page.evaluate('blobUrls.size')==1
 assert not any('http'==u[:4]and not u.startswith(url+'/')for u in requests),requests
 saved=page.evaluate('JSON.parse(localStorage.getItem("sims-pomodoro-mockup:v3"))');assert saved['focus']==2 and saved['break']==17;assert not any(k in saved for k in ['tracks','files','music','musicFolder']);assert page.evaluate('indexedDB.databases().then(x=>x.length)')==0
 page.evaluate('window.dispatchEvent(new Event("pagehide"))');assert page.evaluate('blobUrls.size')==0;page.reload();page.wait_for_function('!document.querySelector("[data-action=start]").disabled');assert page.locator('.sp-local-music-status').inner_text()=='No folder selected';assert page.locator('audio').count()==0;assert page.locator('[data-duration=break]').input_value()=='17'
 for width in [1000,1240]:
  page.set_viewport_size({'width':width,'height':900});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not errors,errors;browser.close()
assert all(hashlib.sha256(Path(n).read_bytes()).hexdigest()==h for n,h in original.items())
report={'localFolderPlayback':True,'musicPickerInBuildSettings':True,'buildAndBuyBothPlayMusic':True,'parentMusicFolderFiltersBuildBuy':True,'shuffledTracksNoImmediateRepeat':True,'oneActiveBlobUrl':True,'liveModeStopsMusicAndStartsObject':True,'catalogStopsObjectAndResumesMusic':True,'changedPickWaitsForLive':True,'countdownNotResetByModes':True,'muteVolumeVisibilityWork':True,'folderReplacementAndCloseRevokeUrls':True,'noExternalRequests':True,'noMusicInStorageOrIndexedDB':True,'sourceMusicFilesUnchanged':True,'reopenRequiresFolderSelection':True,'timerPreferencesPreserved':True,'desktopWidths':[1000,1240],'pageErrors':errors};(out/'LOCAL-MUSIC-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
