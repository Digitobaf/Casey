"""Check logical resize and pointer movement under the desktop's outer scaling."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil,json
repo=Path(__file__).resolve().parents[2]
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1450,'height':1050});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto('http://127.0.0.1:3000/casey/');pg.wait_for_function('!!window.CaseyGratitudeFarm');pg.locator('#caseyGratitudeFarmIcon').dblclick();pg.wait_for_function('CaseyGratitudeFarm.status().ready',timeout=90000);f=next(f for f in pg.frames if f.url.endswith('/Gratitude-Farm.html'));pg.wait_for_function("document.querySelector('#caseyGratitudeFarm iframe').contentWindow.FarmDay?.status().ready",timeout=90000)
 before=pg.evaluate('CaseyGratitudeFarm.status().bounds');f.get_by_role('button',name='Resize Gratitude Farm',exact=True).focus();pg.keyboard.press('ArrowRight');pg.wait_for_function('(w)=>CaseyGratitudeFarm.status().bounds.width===w',arg=before['width']+16);pg.keyboard.press('ArrowDown');pg.wait_for_function('(h)=>CaseyGratitudeFarm.status().bounds.height===h',arg=before['height']+16)
 pg.evaluate("const s=document.querySelector('#screen');s.style.transform='scale(.72)';s.style.transformOrigin='0 0'");before=pg.evaluate('CaseyGratitudeFarm.status().bounds');r=f.locator('.farm-titlebar').bounding_box();pg.mouse.move(r['x']+110,r['y']+8);pg.mouse.down();pg.mouse.move(r['x']+146,r['y']+26,steps=8);pg.mouse.up();pg.wait_for_timeout(100);after=pg.evaluate('CaseyGratitudeFarm.status().bounds');assert abs(after['left']-before['left']-50)<2 and abs(after['top']-before['top']-25)<2,(before,after)
 assert not errors,errors;b.close()
report={'keyboardResizePreserved':True,'pointerDragRespectsPoint72DesktopScale':True,'noPageErrors':True};(repo/'tools/gratitude-farm/CASEY-WINDOW-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
