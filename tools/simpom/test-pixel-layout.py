from pathlib import Path
import sys,json,io
from PIL import Image

from app_support import configure
from playwright.sync_api import sync_playwright
app,out,url,chromium=configure()
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=chromium,args=['--no-sandbox']);page=b.new_page(viewport={'width':1100,'height':850},device_scale_factor=1);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url+'/SimPom.html');page.wait_for_function('!document.querySelector(".sp-live-mode").disabled')
 expected={'.sp-live-mode':(50,50),'.sp-buy':(45,47),'.sp-build':(39,39),'[data-action=volume-up]':(27,27),'[data-action=volume-down]':(27,27),'[data-action=view-left]':(27,27),'[data-action=view-right]':(27,27),'.sp-native-camera':(29,29),'.sp-native-options':(23,23)}
 for selector,(w,h)in expected.items():
  v=page.locator(selector).bounding_box();assert(v['width'],v['height'])==(w,h),(selector,v);assert v['x']==round(v['x'])and v['y']==round(v['y']),(selector,v)
 panel=page.locator('.sp-panel').bounding_box();assert(panel['width'],panel['height'])==(221,183)
 samples=[]
 for mode in ['buy','build']:
  if page.locator('#sims-pomodoro-preview').get_attribute('data-mode')!=mode:page.click('.sp-'+mode)
  page.mouse.move(1000,700);page.evaluate('document.activeElement.blur()');image=Image.open(io.BytesIO(page.screenshot())).convert('RGB');dock=page.locator('.sp-catalog'if mode=='buy'else'.sp-settings').bounding_box();assert dock['height']==100 and dock['x']==panel['x']+221
  for y in [10,25,50,75,90,99]:
   left=image.getpixel((int(panel['x']+220),int(panel['y']+82+y)));right=image.getpixel((int(panel['x']+221),int(panel['y']+82+y)));delta=max(abs(a-b)for a,b in zip(left,right));assert delta<=8,(mode,y,left,right,delta);samples.append(delta)
  page.locator('.sp-panel').screenshot(path=str(out/(mode+'-console.png')))
 page.click('.sp-buy')
 for action in ['prev','next']:
  element=page.locator('[data-action='+action+']');dims=element.evaluate('e=>{const s=getComputedStyle(e,"::before");return [s.width,s.height]}');assert dims==['9px','49px'],dims
 page.keyboard.press('Escape');page.click('.sp-build');assert page.locator('.sp-search').is_visible();page.fill('.sp-search','Manila');page.click('.sp-buy');assert page.locator('.sp-tile').count()==1;page.locator('.sp-tile').click();page.wait_for_function('!document.querySelector(".sp-live-mode").disabled');page.click('.sp-live-mode');assert page.locator('[data-action=pause]').is_enabled();page.click('[data-action=pause]');page.click('.sp-build');assert page.locator('.sp-search').input_value()=='Manila';assert not errors,errors
 report={'nativeSpriteSizes':True,'integerSpriteOrigins':True,'connectorJoinMaxChannelDelta':max(samples),'matchingNative100pxBands':True,'catalogArrows49pxTallOnBothSides':True,'searchInBuildFiltersCatalog':True,'selectionAndPlaybackAfterFiltering':True,'pageErrors':errors};(out/'pixel-checks.json').write_text(json.dumps(report,indent=2));print(json.dumps(report));b.close()
