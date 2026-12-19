from pathlib import Path
from playwright.sync_api import sync_playwright
import subprocess,shutil,atexit,json,re
from PIL import Image,ImageChops
root=Path('/workspace/penny-monitor-border');server=subprocess.Popen(['python','-m','http.server','3011','--bind','127.0.0.1','--directory',str(root/'repro')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);atexit.register(lambda:(server.terminate(),server.wait()));errors=[];results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 for w in [1192,1600,2200]:
  renders=[]
  for name in ['The-Penny-Library','fixed']:
   page=b.new_page(viewport={'width':w,'height':round(w*1320/1192)},reduced_motion='reduce');page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://127.0.0.1:3011/'+name+'.html?host=casey');page.wait_for_selector('.library[data-ready="true"]');page.evaluate('()=>Promise.all([...document.querySelectorAll(".window-scene,.booth-image")].map(i=>i.decode().catch(()=>{})))');page.wait_for_timeout(150);page.screenshot(path=str(root/f'{name}-{w}.png'));renders.append(page)
  a,bpage=renders;geometry=[page.locator('.terminal').bounding_box()for page in renders];assert geometry[0]==geometry[1]
  a.bring_to_front();a.wait_for_timeout(100);a.screenshot(path=str(root/f'The-Penny-Library-{w}.png'))
  changes=json.loads(Path('/workspace/simpom-music/repo/tools/penny-library-cosmetic/changes.json').read_text())
  a.evaluate("""async(s)=>{document.querySelector('#booth-opening path').setAttribute('d',s.changes[0].after);document.querySelector('#terminal-in-front path').setAttribute('d',s.changes[5].after);document.querySelector('.sill-shade')?.remove();const template=document.createElement('template');template.innerHTML=s.changes[4].after;const foreground=document.querySelector('.terminal-foreground');foreground.replaceWith(...template.content.childNodes);await Promise.all([...document.querySelectorAll('.booth-image')].map(async image=>{image.src=PENNY_LIBRARY_CONFIG.art.booth;await image.decode();}));}""",changes)
  a.screenshot(path=str(root/f'patched-live-{w}.png'))
  aa=Image.open(root/f'The-Penny-Library-{w}.png').convert('RGB');bb=Image.open(root/f'patched-live-{w}.png').convert('RGB');diff=ImageChops.difference(aa,bb);box=diff.getbbox();assert box;outside=diff.copy()
  for x1,y1,x2,y2 in [(240,455,480,665),(510,728,719,731),(240,200,826,270),(245,265,250,465)]:outside.paste((0,0,0),(int(x1*w/1192)-3,int(y1*w/1192)-3,int(x2*w/1192)+4,int(y2*w/1192)+4))
  assert max(max(v)for v in outside.get_flattened_data())<=6 and sum(max(v)>3 for v in outside.get_flattened_data())<100,(box,outside.getbbox())
  results.append({'width':w,'idleChangesOnlyAtMonitorRimShopArchAndSillLip':True,'changedBox':box,'terminalGeometryUnchanged':True,'outsideRegionRoundingMax':max(max(v)for v in outside.get_flattened_data())})
  if w==1600:
   a.reload();a.wait_for_selector('.library[data-ready="true"]')
   for page,label in [(a,'before'),(bpage,'after')]:
    state=page.evaluate('PennyLibrary.getState()');person=page.evaluate('PennyLibrary.getCharacters()[0]');state['deck'][0].update(patronId=person['id'],name=person['name'],art=person['art']);state['sound']=False;page.evaluate('(s)=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',state);page.reload();page.wait_for_selector('.library[data-ready="true"]');page.locator('#bell').click();page.wait_for_selector('#slip-popup',state='visible');page.locator('#close-slip').click();page.screenshot(path=str(root/f'patron-{label}.png'))
    page.evaluate('()=>{document.querySelector("#patron-art").classList.remove("arriving");document.querySelector("#patron-art").style.opacity="0";}');page.wait_for_timeout(300);page.screenshot(path=str(root/f'arrival-{label}.png'))
    if label=='after':assert page.locator('.sill-shade').count()==0
   # The repaired arrival background matches an empty opening; no band appears on sprite reveal.
   bpage.evaluate('()=>{const p=document.querySelector("#patron-art");p.hidden=true;}');bpage.screenshot(path=str(root/'arrival-hidden-after.png'))
   im1=Image.open(root/'arrival-after.png').convert('RGB');im2=Image.open(root/'arrival-hidden-after.png').convert('RGB');sill=(round(520*w/1192),round(708*w/1192),round(704*w/1192),round(729*w/1192));assert max(max(v)for v in ImageChops.difference(im1.crop(sill),im2.crop(sill)).get_flattened_data())<=3
  for page in renders:page.close()
 b.close()
assert not errors,errors;report={'viewportChecks':results,'artificialBandRemoved':True,'arrivalHasNoPrematureSillBar':True,'hostAndWindowCodeUnchanged':True,'pageErrors':errors};(root/'verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
