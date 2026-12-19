from pathlib import Path
import sys,json,io
from PIL import Image

from app_support import configure
from playwright.sync_api import sync_playwright
app,out,url,chromium=configure();art=json.loads((Path(__file__).resolve().parents[2]/'previews/simpom/NATIVE-CONSOLE-SOURCE.json').read_text())['assets']
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=chromium,args=['--no-sandbox']);page=b.new_page(viewport={'width':1100,'height':850});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url+'/SimPom.html');page.wait_for_function('!document.querySelector(".sp-live-mode").disabled')
 assert art['back']['file'] in page.locator('.sp-panel').evaluate('e=>getComputedStyle(e,"::before").backgroundImage')
 patchImages=[]
 for mode,button in [('live','.sp-live-mode'),('buy','.sp-buy'),('build','.sp-build')]:
  page.click(button)
  if mode=='live':page.click('[data-action=pause]')
  page.mouse.move(1000,700);page.evaluate('document.activeElement.blur()')
  assert page.locator('#sims-pomodoro-preview').get_attribute('data-mode')==mode
  patch=page.locator('.sp-panel').evaluate('e=>getComputedStyle(e,"::after").backgroundImage');assert art[mode+'Patch']['file'] in patch;patchImages.append(patch)
  for other in ['live','buy','build']:
   face=page.locator('.sp-'+other+'-art');assert art[other]['file']in face.evaluate('e=>getComputedStyle(e).backgroundImage');pos=face.evaluate('e=>getComputedStyle(e).backgroundPositionX');assert (float(pos.rstrip('%px'))!=0)==(mode==other),(mode,other,pos)
  page.locator('.sp-panel').screenshot(path=str(out/(mode+'-console.png')))
  if mode!='live':
   assert page.locator('.sp-native-connector').is_visible();box=page.locator('.sp-panel').bounding_box();image=Image.open(io.BytesIO(page.screenshot())).convert('RGB');S=300/220
   for x,y in [(176,84),(184,86),(200,89),(214,91),(219,102),(218,159),(219,179)]:assert image.getpixel((round(box['x']+x*S),round(box['y']+y*S)))!=(25,27,28),(mode,x,y)
  else:assert not page.locator('.sp-native-connector').is_visible()
 assert len(set(patchImages))==3;assert not errors,errors
 report={'usesNativeUniversalBack':True,'allModeFacesUseOriginalSprites':True,'onlyActiveModeUsesSelectedSpriteState':True,'selectionCChangesWithAllThreeModes':True,'nativeConnectorFillsCameraCornerInBothPanels':True,'closedModeHasNoRectangularConnectorExtension':True,'pageErrors':errors};(out/'native-console.json').write_text(json.dumps(report,indent=2));print(json.dumps(report));b.close()
