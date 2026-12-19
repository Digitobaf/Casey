"""Browser checks for persistent full-pool draws and a renewal on every new day."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
root=Path(__file__).resolve().parent;errors=[];days=[]
def ready(pg):
 pg.wait_for_selector('.library[data-ready="true"]')
 if pg.evaluate('!["waiting","summary"].includes(PennyLibrary.getState().stage)'):pg.wait_for_function('()=>document.querySelector("#slip-popup").open')
def state(pg):return pg.evaluate('PennyLibrary.getState()')
def install(pg,s):pg.evaluate('(s)=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',s);pg.reload();ready(pg)
def arrive(pg):pg.keyboard.press('Backslash');pg.wait_for_function('()=>document.querySelector("#slip-popup").open')
def lookup(pg):
 p=pg.evaluate('PennyLibrary.getState().deck[PennyLibrary.getState().index]');pg.locator('#title-input').fill(p['title']);pg.locator('#title-input').press('Enter');pg.locator('#card-input').fill(p['name']);pg.locator('#card-input').press('Enter');return p
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':900,'height':1100},reduced_motion='reduce');pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto('http://127.0.0.1:3000/The-Penny-Library.html?v=8');ready(pg)
 assert pg.evaluate('PennyLibrary.getCatalogInfo().catalogTitles')==1001 and pg.evaluate('PennyLibrary.getCatalogInfo().totalTitles')==1335
 s=state(pg);s['sound']=False;s['renewedCards']=pg.evaluate('PENNY_LIBRARY_DATA.cardNumbers');install(pg,s)
 # The first introduction remains a valid-card loan; the next scheduled renewal is real.
 arrive(pg);p0=lookup(pg);assert pg.locator('#card-result').inner_text()=='VALID';pg.locator('#decision-input').fill('APPROVED');pg.keyboard.press('ShiftRight');pg.wait_for_function('()=>PennyLibrary.getState().stage==="waiting"')
 for i in range(6):
  current=state(pg);daily=current['dailyRenewal'];assert daily and not daily['done']
  # Place the fixture at the already generated scheduled patron, preserving its book/card.
  if current['index']!=daily['requestIndex']:
   current['index']=daily['requestIndex'];current['results']=[{'index':j,'decision':'APPROVED','correct':True,'penny':1} for j in range(current['index'])];current['stage']='waiting';current['checks']={'title':False,'card':False};current['draft']={'title':'','card':'','decision':'','renewName':''};install(pg,current)
  arrive(pg);person=lookup(pg);assert pg.locator('#card-result').inner_text()=='EXPIRED' and pg.evaluate('(t)=>PennyLibrary.lookupBook(t)',person['title'])=='AVAILABLE'
  pg.reload();ready(pg);assert pg.locator('#card-result').inner_text()=='EXPIRED'
  pg.locator('#decision-input').fill('RENEW');pg.locator('#decision-input').press('Enter');pg.locator('#renew-name-input').fill(person['name']);pg.locator('#renew-name-input').press('Enter');assert state(pg)['dailyRenewal']['done'] and pg.locator('#card-result').inner_text()=='VALID'
  cursor=state(pg)['renewalCursor'];pg.reload();ready(pg);assert pg.locator('#card-result').inner_text()=='VALID' and state(pg)['renewalCursor']==cursor
  days.append({'day':state(pg)['day'],'patron':person['name'],'card':person['card'],'position':daily['requestIndex']})
  s=state(pg);s.update(completed=True,stage='summary',results=[{'index':j,'decision':'APPROVED','correct':True,'penny':1} for j in range(len(s['deck']))],index=len(s['deck']));install(pg,s);old=set(state(pg)['requestTitlePool']['used']);pg.locator('#new-day').click();fresh=state(pg);assert old.issubset(set(fresh['requestTitlePool']['used'])) and len(fresh['requestTitlePool']['used'])>len(old)
 # Entries beyond the old 120-title limit survive a real save/load and rollover.
 s=state(pg);keys=pg.evaluate(r"""PENNY_LIBRARY_BOOKS.slice(0,500).map(b=>b.title.normalize('NFD').replace(/\p{M}/gu,'').replace(/[‘’]/g,"'"))""");s['requestTitlePool']={'version':1,'cycle':1,'used':keys};s['recentTitleKeys']=keys[-120:];s.update(completed=True,stage='summary',results=[{'index':j,'decision':'APPROVED','correct':True,'penny':1} for j in range(len(s['deck']))],index=len(s['deck']));install(pg,s);assert set(keys).issubset(set(state(pg)['requestTitlePool']['used']));pg.locator('#new-day').click();new=state(pg);assert not set(keys).intersection((p.get('correctTitle') or p['title']).replace('’',"'") for p in new['deck']);pg.reload();ready(pg);assert set(keys).issubset(set(state(pg)['requestTitlePool']['used']))
 # A previous save is migrated without losing its active transcription or payments.
 legacy=state(pg);legacy.pop('requestTitlePool');legacy['requestPolicyVersion']=1;legacy['recentTitleKeys']=keys[-120:];legacy.update(stage='card',checks={'title':True,'card':False},draft={'title':legacy['deck'][0]['title'],'card':'00','decision':'','renewName':''});original=legacy['deck'][0]['title'];install(pg,legacy);assert state(pg)['deck'][0]['title']==original and pg.locator('#card-input').input_value()=='00' and set(keys[-120:]).issubset(set(state(pg)['requestTitlePool']['used']))
 ctx.close()
 # A missing main asset must not launch with the old tiny fallback catalog.
 ctx=b.new_context();pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.route('**/assets/real-books.js*',lambda route:route.abort());pg.goto('http://127.0.0.1:3000/The-Penny-Library.html?v=8');assert 'catalog could not load' in pg.locator('#work-status').inner_text() and pg.evaluate('typeof PennyLibrary')=='undefined';ctx.close();b.close()
assert not errors,errors
report={'catalogTitles':1001,'totalRequestTitles':1335,'dailyRenewalWorksWithAllCardsPreviouslyRenewed':True,'sixDaysEachHaveAvailableBookAndExpiredCard':days,'dailyExpiryAndCompletedRenewalSurviveReload':True,'renewalSoundCursorNotDuplicatedByReload':True,'usedTitlesBeyond120PersistAcrossReloadAndNewDay':True,'legacyActiveTitleAndPartialCardPreserved':True,'missingMainCatalogDoesNotUseSmallFallback':True,'pageErrors':errors}
(root/'review/pool-persistence.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
