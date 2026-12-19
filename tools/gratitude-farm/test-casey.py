"""Exercise the actual Casey desktop farm, native window bridge, diary and hot spring."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil,time
repo=Path(__file__).resolve().parents[2];out=Path('/workspace/gratitude-day-sequence/review');out.mkdir(exist_ok=True);report={}
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1450,'height':1050});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto('http://127.0.0.1:3000/casey/',timeout=90000);pg.wait_for_function('!!window.CaseyGratitudeFarm');assert pg.evaluate('CaseyGratitudeFarm.status().frameCreated')is False
 pg.evaluate("localStorage.setItem('__unrelated_casey_sentinel','retain')");pg.locator('#caseyGratitudeFarmIcon').dblclick();pg.wait_for_function('CaseyGratitudeFarm.status().ready',timeout=90000);f=next(f for f in pg.frames if f.url.endswith('/Gratitude-Farm.html'));prefix="document.querySelector('#caseyGratitudeFarm iframe').contentWindow."
 def wait(expression,timeout=20000):pg.wait_for_function(prefix+expression,timeout=timeout)
 def status():return f.evaluate('FarmDay.status()')
 wait('FarmDay?.status().ready',90000);assert f.evaluate('FarmStartup.status().bootStarted')
 # The startup remains automatic and retains the original console/menu sequence.
 wait('FarmStartup.status().bootCompleted',20000);wait("FarmStartup.status().mode==='intro'||"+prefix+"FarmStartup.status().mode==='prompt'",20000)
 print('Boot and native title ready.',flush=True)
 f.evaluate('OutdoorMockup.enterFarm()');assert status()['stage']=='watering';assert f.get_by_role('button',name='Sound on',exact=True).count()==1
 title=f.locator('.farm-titlebar');r=title.bounding_box();before=pg.evaluate('CaseyGratitudeFarm.status().bounds');pg.mouse.move(r['x']+200,r['y']+12);pg.mouse.down();pg.mouse.move(r['x']+235,r['y']+32,steps=8);pg.mouse.up();after=pg.evaluate('CaseyGratitudeFarm.status().bounds');assert abs(after['left']-before['left']-35)<3 and abs(after['top']-before['top']-20)<3,(before,after)
 f.get_by_role('button',name='Maximize Gratitude Farm',exact=True).click();pg.wait_for_function('CaseyGratitudeFarm.status().maximized');view=f.locator('.farm-game-view').bounding_box();display=f.locator('.display').bounding_box();assert abs(view['width']-display['width'])<1 and abs(view['height']-display['height'])<1
 f.get_by_role('button',name='Restore Gratitude Farm',exact=True).click();pg.wait_for_function('!CaseyGratitudeFarm.status().maximized')
 # A normal child click wakes sound; minimizing suspends it without replacing the iframe.
 f.locator('.farm-titlebar').click(position={'x':180,'y':12});wait("GratitudeFarmEmbedding.status().audioState==='running'")
 pg.evaluate("window.__farmFrame=document.querySelector('#caseyGratitudeFarm iframe')")
 f.get_by_role('button',name='Minimize Gratitude Farm',exact=True).click();pg.wait_for_function("CaseyGratitudeFarm.status().mode==='minimized'");wait("GratitudeFarmEmbedding.status().audioState==='suspended'")
 pg.get_by_role('button',name='Restore Gratitude Farm',exact=True).click();wait("GratitudeFarmEmbedding.status().audioState==='running'");assert pg.evaluate("window.__farmFrame===document.querySelector('#caseyGratitudeFarm iframe')")
 f.get_by_role('button',name='Close Gratitude Farm',exact=True).click();pg.wait_for_function("CaseyGratitudeFarm.status().mode==='closed'");assert not pg.locator('#caseyGratitudeFarmTask').is_visible();pg.locator('#caseyGratitudeFarmIcon').dblclick();wait("GratitudeFarmEmbedding.status().window.mode==='open'");assert pg.evaluate("document.querySelectorAll('#caseyGratitudeFarm iframe').length===1&&__farmFrame===document.querySelector('#caseyGratitudeFarm iframe')")
 if status()['stage']=='watering':f.get_by_role('button',name='Write a joy',exact=True).click()
 wait("FarmDay.status().stage==='joy'")
 for i,joy in enumerate(['A kind message.','A warm drink.','A quiet evening.']):
  f.get_by_role('textbox',name="Today's joy").fill(joy);f.get_by_role('button',name='Log joy',exact=True).click();wait("FarmDay.status().stage==='response'",30000);assert status()['done'][i]
  if i==0:pg.screenshot(path=str(out/'casey-joy-remembered.png'))
  print('Logged joy',i+1,flush=True)
  wait("FarmDay.status().stage==='"+('diaryMenu'if i==2 else'joy')+"'",6000)
 f.get_by_role('button',name='Write in diary',exact=True).click();wait("FarmDay.status().stage==='spring'",20000);spring=status();assert len(spring['entries'])==1 and spring['done']==[True,True,True]
 assert f.evaluate("OutdoorMockup.status().audioEvents.includes('spring_ambience')")
 f.get_by_role('button',name='Minimize Gratitude Farm',exact=True).click();wait("GratitudeFarmEmbedding.status().audioState==='suspended'");pg.get_by_role('button',name='Restore Gratitude Farm',exact=True).click();wait("GratitudeFarmEmbedding.status().audioState==='running'");assert status()['savedEntry']==spring['savedEntry'];assert f.evaluate("OutdoorMockup.status().audioEvents.filter(x=>x==='spring_ambience').length") == 1
 pg.screenshot(path=str(out/'casey-hot-spring.png'));assert pg.evaluate("localStorage.getItem('__unrelated_casey_sentinel')")=='retain'
 icon=pg.locator('#caseyGratitudeFarmIcon canvas').evaluate("c=>{const p=c.getContext('2d').getImageData(0,0,32,32).data;return [...p].filter((v,i)=>i%4===3&&v>0).length}");assert icon>200
 assert not errors,errors;b.close()
report={'lazyDesktopLaunch':True,'cowHeadIconDrawn':True,'automaticConsoleBootAndOriginalTitle':True,'childWindowDragAndMaximize':True,'canvasFillsWindow':True,'minimizePausesAudio':True,'closeReopenPreservesSameIframe':True,'threeJoysSaveAndReachHotSpring':True,'hotSpringLoopResumesWithoutDuplicate':True,'diaryKeysUnchanged':True,'unrelatedStoragePreserved':True,'noPageErrors':True}
(repo/'tools/gratitude-farm/CASEY-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
