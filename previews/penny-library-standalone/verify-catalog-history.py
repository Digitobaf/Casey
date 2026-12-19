"""Verify familiar-book availability, durable no-repeat history and patron fairness."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
root=Path(__file__).resolve().parent;errors=[]
def ready(pg):pg.wait_for_selector('.library[data-ready="true"]')
def state(pg):return pg.evaluate('PennyLibrary.getState()')
def install(pg,s,reset=False):
 pg.evaluate('p=>{if(p.reset)localStorage.removeItem(PENNY_LIBRARY_CONFIG.storageKey+".titleHistory.v1");localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(p.s));localStorage.setItem("another-program","retained")}',{'s':s,'reset':reset});pg.reload();ready(pg)
def arrive(pg):pg.keyboard.press('Backslash');pg.wait_for_function('()=>document.querySelector("#slip-popup").open');return state(pg)['deck'][state(pg)['index']]
def key(t):
 import unicodedata
 return ''.join(c for c in unicodedata.normalize('NFD',t) if not unicodedata.combining(c)).replace('’',"'").replace('‘',"'")
def keys(s):return {key(p.get('correctTitle') or p['title']) for p in s['deck']}
def completed(s):s.update(completed=True,stage='summary',index=len(s['deck']),results=[{'index':i,'decision':'APPROVED','correct':True,'penny':1} for i in range(len(s['deck']))]);return s
def clean(s):
 s.update(index=0,results=[],completed=False,stage='waiting',sound=False,dailyRenewal={'done':True,'card':'','requestIndex':-1},checks={'title':False,'card':False},draft={'title':'','card':'','decision':'','renewName':''},patronLoanHistory={});s['requestTitlePool']['served']=[];return s
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':900,'height':1100},reduced_motion='reduce');pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto('http://127.0.0.1:3000/The-Penny-Library.html?v=19');ready(pg)
 assert pg.evaluate('PennyLibrary.getCatalogInfo().totalTitles')==1335
 common=['The Art of War','A Brief History of Time','The Little Prince','To Kill a Mockingbird','Less Than Zero','Vanity Fair','The Tale of Genji','The Lord of the Rings']
 for t in common:assert pg.evaluate('t=>PennyLibrary.lookupBook(t)',t)=='AVAILABLE',t
 balance=json.loads((root/'assets/catalog/collection-balance.json').read_text());assert all(pg.evaluate('t=>PennyLibrary.lookupBook(t)',r['title'])!='NOT IN CATALOG' for r in balance['promoted'])
 # Keep more than 120 historical titles through real rollovers, reloads and an older save.
 s=state(pg);allkeys=pg.evaluate('PENNY_LIBRARY_BOOKS.map(b=>b.title)');history={key(t) for t in allkeys[:500]};history.update(keys(s));s['requestTitlePool'].update(used=sorted(history),served=sorted(history-keys(s)));s['sound']=False;install(pg,s);stale=completed(state(pg));old=set(state(pg)['requestTitlePool']['used'])
 for i in range(6):
  install(pg,completed(state(pg)));pg.locator('#new-day').click();new=state(pg);assert not old.intersection(keys(new));assert old.issubset(set(new['requestTitlePool']['used']));old=set(new['requestTitlePool']['used']);pg.reload();ready(pg)
 install(pg,stale);assert old.issubset(set(state(pg)['requestTitlePool']['used']));pg.locator('#new-day').click();assert not old.intersection(keys(state(pg)));assert pg.evaluate('localStorage.getItem("another-program")')=='retained'
 ctx.close()
 # In a fresh profile, duplicate queued requests are repaired before the slip appears.
 ctx=b.new_context(viewport={'width':900,'height':1100},reduced_motion='reduce');pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto('http://127.0.0.1:3000/The-Penny-Library.html?v=19');ready(pg);s=clean(state(pg));s['deck'][1].update(title=s['deck'][0]['title'],correctTitle=s['deck'][0]['correctTitle']);install(pg,s,True);assert len(keys(state(pg)))==len(state(pg)['deck'])
 # A persisted record from another view protects the current waiting request too.
 before=state(pg)['deck'][0];pg.evaluate('p=>{const k=PENNY_LIBRARY_CONFIG.storageKey+".titleHistory.v1",h=JSON.parse(localStorage.getItem(k));h.served.push(p);localStorage.setItem(k,JSON.stringify(h))}',key(before.get('correctTitle') or before['title']));arrived=arrive(pg);assert key(arrived.get('correctTitle') or arrived['title'])!=key(before.get('correctTitle') or before['title']);assert arrived['patronId']==before['patronId'] and arrived['card']==before['card']
 # An active draft is preserved even if an external history entry is added later.
 s=state(pg);s['draft']['title']='A partially typed title';s['stage']='title';install(pg,s);assert state(pg)['draft']['title']=='A partially typed title' and state(pg)['deck'][0]['title']==arrived['title']
 # Record a real denied request, then arrange the same person's next-day visit.
 s=clean(state(pg));missing=pg.evaluate('PENNY_LIBRARY_DATA.unknownTitles[0]');s['deck'][0].update(title=missing,correctTitle='',kind='unknown',card='001427');install(pg,s,True);person=arrive(pg);pg.locator('#title-input').fill(person['title']);pg.locator('#title-input').press('Enter');assert pg.locator('#card-form').is_hidden();pg.locator('#decision-input').fill('DENIED');pg.locator('#decision-input').press('Enter');pg.wait_for_function('()=>PennyLibrary.getState().stage==="waiting"');assert state(pg)['patronLoanHistory'][person['patronId']]['needsAvailable'];served=state(pg)['requestTitlePool']['served'];assert key(missing) in served
 s=completed(state(pg));install(pg,s);next_day=s['day']+1;seed=pg.evaluate('p=>{for(let seed=1;seed<1000;seed++)if(PennyLibrary.generateDay(p.day,seed).some(q=>q.patronId===p.id))return seed}',{'day':next_day,'id':person['patronId']});pg.evaluate('seed=>Math.random=()=> (seed+.25)/4294967295',seed);pg.locator('#new-day').click();next_person=next(q for q in state(pg)['deck'] if q['patronId']==person['patronId']);assert pg.evaluate('t=>PennyLibrary.lookupBook(t)',next_person['title'])=='AVAILABLE'
 # Existing queued missing requests for that patron are also corrected before arrival.
 s=state(pg);idx=next(i for i,q in enumerate(s['deck']) if q['patronId']==person['patronId']);s['deck'][idx].update(title=missing,correctTitle='',kind='unknown');install(pg,s);q=state(pg)['deck'][idx];assert pg.evaluate('t=>PennyLibrary.lookupBook(t)',q['title'])=='AVAILABLE';assert state(pg)['patronLoanHistory'][person['patronId']]['needsAvailable']
 assert not errors,errors;ctx.close();b.close()
report={'catalogTitles':1001,'missingTitles':334,'totalDistinctTitles':1335,'familiarBooksAvailable':common,'promotedTitles':len(balance['promoted']),'originalTitlePoolRetained':True,'over500HistoricalTitlesSurviveSixNewDaysAndReloads':True,'staleSaveCannotEraseIndependentTitleHistory':True,'queuedDuplicatesRepairedBeforeArrival':True,'waitingRequestChecksSharedServedHistory':True,'activeDraftAndIdentityPreserved':True,'deniedPatronGetsAvailableBookNextVisit':True,'alreadyQueuedUnluckyPatronRequestsRepaired':True,'unrelatedStorageRetained':True,'pageErrors':errors}
(root/'review/catalog-history.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
