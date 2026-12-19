"""Force the random-day shuffle to repeat the previous patron, then exercise rollover."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
root=Path(__file__).resolve().parent;errors=[];tested=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(reduced_motion='reduce');pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto('http://127.0.0.1:3000/The-Penny-Library.html?v=6');pg.wait_for_selector('.library[data-ready="true"]')
 for day,seed,force_collision in [(1,1001,True),(2,2019,True),(3,3300,True),(4,4444,False)]:
  planned=pg.evaluate('p=>PennyLibrary.generateDay(p.day,p.seed)',{'day':day+1,'seed':seed})
  last=planned[0] if force_collision else planned[1]
  saved=pg.evaluate('PennyLibrary.getState()');saved.update(day=day,completed=True,index=10,stage='summary',results=[{'index':i,'decision':'APPROVED','correct':True,'penny':1} for i in range(10)])
  saved['deck']=pg.evaluate('p=>PennyLibrary.generateDay(p.day,p.seed)',{'day':day,'seed':seed+1});saved['deck'][-1].update(patronId=last['patronId'],name=last['name'],art=last['art'])
  pg.evaluate('(s)=>{localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s));localStorage.setItem("unrelated-program","retain");}',saved);pg.reload();pg.wait_for_selector('#summary:not([hidden])')
  pg.evaluate('s=>{Math.random=()=>(s+.25)/4294967295;}',seed);pg.locator('#new-day').click()
  next_day=pg.evaluate('PennyLibrary.getState()');first=next_day['deck'][0]['patronId']
  assert first!=last['patronId'] and len(set(p['patronId'] for p in next_day['deck']))==10
  assert next_day['previousPatronId']==last['patronId'] and next_day['day']==day+1 and next_day['stage']=='waiting' and not next_day['results']
  pg.reload();pg.wait_for_selector('.library[data-ready="true"]');assert pg.evaluate('PennyLibrary.getState().deck[0].patronId')==first and pg.evaluate('localStorage.getItem("unrelated-program")')=='retain'
  tested.append({'previousLast':last['name'],'nextFirst':next_day['deck'][0]['name'],'forcedRandomCollision':force_collision})
 assert not errors,errors;ctx.close();b.close()
report={'newDayDoesNotRepeatPreviousLastPatron':True,'summaryReloadPreservesRolloverProtection':True,'newDayReloadPreservesFirstPatron':True,'eachDayStillHasTenDistinctPatrons':True,'unrelatedStorageRetained':True,'cases':tested,'pageErrors':errors}
(root/'review/day-boundary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
