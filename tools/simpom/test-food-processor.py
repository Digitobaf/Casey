"""Original 2x XLR8R sizing and reused, uninterrupted smoothie motor loop."""
import json
from app_support import configure
from playwright.sync_api import sync_playwright
app,out,url,chromium=configure();errors=[]
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=chromium,args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(viewport={'width':1100,'height':850});page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url+'/SimPom.html');page.wait_for_function('!document.querySelector("[data-action=start]").disabled')
 def pick(name):
  if not page.locator('.sp-catalog').is_visible():page.click('[data-action=catalog]')
  page.fill('.sp-search',name);page.locator('.sp-tile').click();page.wait_for_function('!document.querySelector("[data-action=start]").disabled')
 pick('XLR8R');sizes=[]
 for _ in range(4):
  c=page.locator('.sp-canvas');sizes.append(c.evaluate('c=>({...c.dataset})'));assert float(c.get_attribute('data-scale'))==2;assert c.get_attribute('data-enhanced')=='false';page.click('[data-action=right]')
 pick('Fruitally Perfect');page.click('[data-action=start]');audio=page.locator('audio[data-event=foodproc_srun]');page.wait_for_function('document.querySelector("audio[data-event=foodproc_srun]")?.currentTime>.1');assert audio.evaluate('a=>a.loop&&!a.paused');src=audio.get_attribute('src');expected=page.evaluate('SIMS_OBJECTS.find(o=>o.id==="9fa148dc").sounds.foodproc_srun.clips[0].file');assert src==expected;handle=audio.element_handle();graphics=set()
 for _ in range(16):graphics.add(page.locator('.sp-canvas').get_attribute('data-graphic'));page.wait_for_timeout(220)
 assert len(graphics)>=5;assert handle.evaluate('a=>a.isConnected&&!a.paused&&a.loop');assert page.locator('audio[data-event=foodproc_srun]').count()==1;page.click('[data-action=pause]');assert page.locator('audio').count()==0;assert not errors,errors
 report={'originalFoodProcessorAt2xAllViews':[{k:s[k]for k in ['view','scale','enhanced']}for s in sizes],'smoothieMotorMatchesProcessor':True,'smoothieAnimationStatesSeen':sorted(graphics),'motorContinuesAcrossGraphicLoops':True,'pauseStopsMotor':True,'pageErrors':errors};(out/'FOOD-PROCESSOR-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));b.close()
