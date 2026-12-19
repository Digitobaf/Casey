"""Delay the heart and an animal independently; first visible XP chrome must have a heart."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
repo=Path(__file__).resolve().parents[2];data=json.loads((repo/'assets/apps/gratitude-farm/data.json').read_text());held={};errors=[]
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1100,'height':900});pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.add_init_script('''(()=>{function sample(){const r=document.querySelector('#farmWindow'),c=r?.querySelector('.farm-titlebar canvas');if(c&&getComputedStyle(r).visibility==='visible'){const px=c.getContext('2d').getImageData(0,0,20,20).data;window.firstVisibleTitleHeart=[...px].filter((v,i)=>i%4===3&&v>128).length;return;}requestAnimationFrame(sample);}requestAnimationFrame(sample);})();''')
 for name,path in [('heart',data['images']['glossy_heart']),('cow',data['images']['calm_cow_3'])]:
  def intercept(route,request,name=name):
   if '/Gratitude-Farm.html' not in route.request.frame.url:route.continue_();return
   held[name]=route
  pg.route('**'+path,intercept)
 pg.goto('http://127.0.0.1:3000/casey/',timeout=90000,wait_until='domcontentloaded');pg.wait_for_function('!!window.CaseyGratitudeFarm');pg.locator('#caseyGratitudeFarmIcon').dblclick()
 pg.wait_for_function('CaseyGratitudeFarm.status().ready',timeout=90000);f=next(f for f in pg.frames if f.url.endswith('/Gratitude-Farm.html'))
 prefix="document.querySelector('#caseyGratitudeFarm iframe').contentWindow."
 pg.wait_for_function(prefix+'FarmWindow!==undefined')
 for _ in range(100):
  if 'heart'in held and 'cow'in held:break
  pg.wait_for_timeout(20)
 assert 'heart'in held and 'cow'in held,list(held)
 assert f.locator('#farmWindow').evaluate("n=>getComputedStyle(n).visibility")=='hidden'
 held['heart'].continue_()
 pg.wait_for_function(prefix+'firstVisibleTitleHeart>0',timeout=10000)
 assert not f.evaluate('FarmActors.status().ready')
 heart=f.locator('.farm-titlebar .farm-app-icon').evaluate('''c=>{const p=c.getContext('2d').getImageData(0,0,20,20).data;let red=0,edge=0,left=0,right=0;for(let y=0;y<20;y++)for(let x=0;x<20;x++){const i=(y*20+x)*4;if(p[i+3]<128)continue;if(p[i]>120&&p[i]>p[i+1]*1.5)red++;if(x===0||y===0||x===19||y===19)edge++;if(y<10){if(x<10)left++;else right++;}}return{red,edge,left,right}}''')
 assert heart['red']>55 and heart['edge']==0 and heart['left']>10 and heart['right']>10,heart
 assert f.locator('#farmWindow').evaluate("n=>getComputedStyle(n).visibility")=='visible'
 held['cow'].continue_();pg.wait_for_function(prefix+'FarmActors.status().ready',timeout=90000)
 f.evaluate('OutdoorMockup.enterFarm()');assert f.locator('.farm-titlebar .farm-app-icon').evaluate("c=>[...c.getContext('2d').getImageData(0,0,20,20).data].filter((v,i)=>i%4===3&&v>128).length")==f.evaluate('firstVisibleTitleHeart')
 f.locator('.farm-titlebar').screenshot(path='/tmp/farm-startup-title-heart.png');assert not errors,errors;b.close()
report={'chromeWaitsOnlyForItsHeart':True,'firstVisibleTitleBarHasHeart':True,'heartAppearsWhileAnimalLoadingIsBlocked':True,'unclippedGlossyHeartPixels':heart,'heartRemainsOnEnteringFarm':True,'noPageErrors':True}
(repo/'tools/gratitude-farm/TITLE-HEART-STARTUP-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
