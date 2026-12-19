"""Check the larger request card and restored publication metadata."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
root=Path(__file__).resolve().parent;errors=[];sizes=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':1000,'height':1200},reduced_motion='reduce');page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://127.0.0.1:3000/The-Penny-Library.html?v=21');page.wait_for_selector('.library[data-ready="true"]');page.locator('#bell').click();page.wait_for_selector('#slip-popup',state='visible')
 for w,h in [(1000,1200),(390,844),(320,740),(640,360)]:
  page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(40);box=page.locator('#slip-popup').bounding_box();old=min(270,w*(.45 if w<=700 else .44),(h-90)*.73690775);assert abs(box['width']/old-1.4)<.003,(box,old);assert box['x']>=0 and box['y']>=0 and box['x']+box['width']<=w+1 and box['y']+box['height']<=h+1;sizes.append({'viewport':[w,h],'paperWidth':box['width'],'scaleFromPrevious':round(box['width']/old,4)})
 page.set_viewport_size({'width':1000,'height':1200});saved=page.evaluate('PennyLibrary.getState()');saved['deck'][0]['title']='Hangover Square';saved['checks']={'title':False,'card':False};saved['draft']={'title':'','card':'','decision':'','renewName':''};saved['stage']='title';page.evaluate('(s)=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',saved);page.reload();page.wait_for_selector('.library[data-ready="true"]');page.locator('#title-input').fill('Hangover Square');page.locator('#title-input').press('Enter');metadata=page.locator('#terminal-history').inner_text();assert 'PUBLISHED: 1941' in metadata and metadata.index('1941')<metadata.index('AVAILABLE'),metadata
 coverage=page.evaluate('()=>({count:PENNY_LIBRARY_BOOKS.length,withYear:PENNY_LIBRARY_BOOKS.filter(b=>b.year).length})');assert coverage=={'count':1001,'withYear':993},coverage
 # A legitimately undated record retains the row rather than hiding it.
 saved['deck'][0]['title']='The Golden Ass';page.evaluate('(s)=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',saved);page.reload();page.wait_for_selector('.library[data-ready="true"]');page.locator('#title-input').fill('The Golden Ass');page.locator('#title-input').press('Enter');assert 'PUBLISHED: Not recorded' in page.locator('#terminal-history').inner_text()
 assert not errors,errors;b.close()
report={'slipIs40PercentLargerAtTestedSizes':sizes,'catalogDateCoverage':coverage,'exampleRestored':'Hangover Square — 1941','publicationLineAboveAvailability':True,'unsourcedDatesSayNotRecorded':True,'pageErrors':errors};(root/'review/current-update.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
