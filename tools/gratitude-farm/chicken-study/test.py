"""Exercise the actual private study, with real imported sprites, in Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib,json,shutil,time
root=Path('/workspace/gratitude-chicken-study');root.mkdir(exist_ok=True)
repo=Path(__file__).resolve().parents[3];farm=Path('/workspace/gratitude-day-sequence/preview/Gratitude-Farm.html');oldhash=hashlib.sha256(farm.read_bytes()).hexdigest()
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);c=b.new_context(viewport={'width':1200,'height':900});c.add_init_script("window.studyWrites=[];const oldWrite=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){studyWrites.push(k);return oldWrite.call(this,k,v);};");pg=c.new_page();errors=[];requests=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.goto('http://127.0.0.1:3000/chicken/',timeout=30000);pg.wait_for_function('window.ChickenStudy?.status().ready');pg.get_by_role('button',name='Rest',exact=True).click();pg.screenshot(path=str(root/'study.png'))
 movement=[];allposes=set()
 for key,name,face in [('ArrowUp','Back left','NW'),('ArrowRight','Back right','NE'),('ArrowDown','Front right','SE'),('ArrowLeft','Front left','SW')]:
  pg.evaluate("Object.assign(state,{x:192,y:130,mode:'idle',route:[],distance:0});keys.clear();")
  pg.locator('#yard').focus();pg.keyboard.down(key);end=time.monotonic()+1.1;poses=set()
  while time.monotonic()<end:
   s=pg.evaluate('ChickenStudy.status()');poses.add(s['pose']);pg.wait_for_timeout(40)
  pg.keyboard.up(key);s=pg.evaluate('ChickenStudy.status()');assert s['facing']==face and len(poses)>=3,(face,s,poses);assert abs((s['x']-192)/(s['y']-130))>1.99 and abs((s['x']-192)/(s['y']-130))<2.01,s
  movement.append({'direction':face,'distance':s['distance'],'poses':sorted(poses)});allposes|=poses;pg.locator('#detail').screenshot(path=str(root/(face+'.png')))
 # Record a small fixed-root walk inspection; no sprite scaling or reaction substitution.
 pg.get_by_role('button',name='Replay',exact=True).click();pg.locator('#yard').focus();pg.keyboard.down('ArrowLeft');frames=[]
 for i in range(12):frames.append(pg.locator('#detail').screenshot());pg.wait_for_timeout(70)
 pg.keyboard.up('ArrowLeft')
 from PIL import Image
 import io
 ims=[Image.open(io.BytesIO(f)).convert('RGB')for f in frames];ims[0].save(root/'calm-walk.gif',save_all=True,append_images=ims[1:],duration=90,loop=0)
 pg.get_by_role('button',name='Peck',exact=True).click();end=time.monotonic()+1.2;peck=set()
 while time.monotonic()<end:peck.add(pg.evaluate('ChickenStudy.status().pose'));pg.wait_for_timeout(45)
 assert len(peck)>=4,peck;allposes|=peck
 pg.get_by_role('button',name='Pause',exact=True).click();before=pg.evaluate('ChickenStudy.status()');pic=pg.locator('#yard').screenshot();pg.wait_for_timeout(300);after=pg.evaluate('ChickenStudy.status()');assert before==after and pic==pg.locator('#yard').screenshot()
 pg.get_by_role('button',name='Resume',exact=True).click();pg.get_by_role('button',name='Show feet guide',exact=True).click();assert pg.get_by_role('button',name='Show feet guide').get_attribute('aria-pressed')=='true'
 # Real alpha pixels touch the ground for every allowed pose, including pecks.
 feet=pg.evaluate("""(()=>{const rows=[];for(const [key,im]of Object.entries(images)){const f=DATA.frames[key],c=document.createElement('canvas');c.width=im.width;c.height=im.height;const g=c.getContext('2d');g.drawImage(im,0,0);const a=g.getImageData(0,0,im.width,im.height).data;let bottom=-1;for(let y=0;y<im.height;y++)for(let x=0;x<im.width;x++)if(a[(y*im.width+x)*4+3]>0)bottom=Math.max(bottom,y);rows.push({frame:Number(key),nativeSize:im.width===f.size[0]&&im.height===f.size[1],groundAnchor:f.anchor[1]===bottom});}return rows;})()""")
 assert all(r['nativeSize']and r['groundAnchor']for r in feet),feet
 denied={9,10,11,12,13,14,21,22,23,24,25,26,27,28,29};assert not allposes&denied and not set(pg.evaluate('Object.keys(images).map(Number)'))&denied
 pg.get_by_role('button',name='Rest',exact=True).click();pg.locator('#yard').click(position={'x':pg.locator('#yard').bounding_box()['width']*.65,'y':pg.locator('#yard').bounding_box()['height']*.65});assert pg.evaluate('ChickenStudy.status().route.length')>0;pg.wait_for_timeout(300);assert pg.evaluate('ChickenStudy.status().action')=='walk'
 pg.get_by_role('button',name='Play reference',exact=True).click();pg.wait_for_timeout(2200);r=pg.evaluate("({time:reference.currentTime,muted:reference.muted,paused:reference.paused})");assert r['muted']and not r['paused']and r['time']<7.1,r;pg.get_by_role('button',name='Pause reference',exact=True).click()
 assert pg.evaluate('studyWrites')==[] and not errors,(pg.evaluate('studyWrites'),errors);assert all(u.startswith(('http://127.0.0.1:3000/chicken/','data:','blob:'))for u in requests),requests
 pg.set_viewport_size({'width':390,'height':844});pg.wait_for_timeout(100);assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1');pg.screenshot(path=str(root/'study-mobile.png'));b.close()
assert oldhash==hashlib.sha256(farm.read_bytes()).hexdigest()
report={'source':'gfarm_pete_dog_animals.zip','studyOnly':True,'farmHTMLRetainedByteForByte':True,'fourDirectionMovement':movement,'observedPeckPoses':sorted(peck),'groundContactAndOriginalSize':feet,'reactionAlarmAndWideEyedPosesExcluded':True,'pauseAndResumeWork':True,'clickToWalkWorks':True,'referenceLoopsBeforePickupAndIsMuted':True,'noStorageWrites':True,'noExternalRequests':True,'noPageErrors':True,'mobileFitsViewport':True,'qualification':'Candidate cycle order and cadence, not yet declared an exact match to in-game locomotion.'}
(here:=Path(__file__).resolve().parent/'VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
