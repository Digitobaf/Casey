"""Exercise number-or-name lookup, request uniqueness and recent-day history."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
root=Path(__file__).resolve().parent;errors=[]
def ready(pg):
 pg.wait_for_selector('.library[data-ready="true"]')
 if pg.evaluate('!["waiting","summary"].includes(PennyLibrary.getState().stage)'):pg.wait_for_function('()=>document.querySelector("#slip-popup").open')
def state(pg):return pg.evaluate('PennyLibrary.getState()')
def install(pg,s):pg.evaluate('(s)=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',s);pg.reload();ready(pg)
def lookup(pg):
 p=pg.evaluate('PennyLibrary.getState().deck[PennyLibrary.getState().index]');pg.locator('#title-input').fill(p['title']);pg.locator('#title-input').press('Enter');return p
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':900,'height':1100},reduced_motion='reduce');pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto('http://127.0.0.1:3000/The-Penny-Library.html?v=6');ready(pg)
 base=state(pg);base['sound']=False;base['dailyRenewal']={'done':True,'card':'','requestIndex':-1};base['stage']='title';base['deck'][0].update(title='The House on Briar Lane',card='001427',kind='ordinary',correctTitle='');install(pg,base);patron=lookup(pg)
 pg.locator('#card-input').fill('Wrong Name');pg.locator('#card-input').press('Enter');assert not state(pg)['checks']['card']
 pg.locator('#card-input').fill(patron['name']);pg.reload();ready(pg);assert pg.locator('#card-input').input_value()==patron['name'];pg.locator('#card-input').press('Enter');assert pg.locator('#card-result').inner_text()=='VALID'
 pg.locator('#decision-input').fill('APPROVED');pg.keyboard.press('ShiftRight');pg.wait_for_function('()=>PennyLibrary.getState().stage==="waiting"');assert state(pg)['results'][0]['correct']
 for card_number,expected in [('004892','EXPIRED'),('not-a-card','NOT VALID')]:
  s=base.copy();s['deck'][0]['card']=card_number;install(pg,s);p2=lookup(pg);pg.locator('#card-input').fill(p2['name']);pg.locator('#card-input').press('Enter');assert pg.locator('#card-result').inner_text()==expected
  if expected=='EXPIRED':
   pg.locator('#decision-input').fill('RENEW');pg.locator('#decision-input').press('Enter');pg.locator('#renew-name-input').fill(p2['name']);pg.locator('#renew-name-input').press('Enter');assert pg.locator('#card-result').inner_text()=='VALID'
 # New and replacement requests all reserve their canonical book title, even for typos.
 s=state(pg);s.update(index=0,results=[],completed=False,stage='waiting',checks={'title':False,'card':False},draft={'title':'','card':'','decision':'','renewName':''},recentTitleKeys=[]);s['deck']=pg.evaluate('PennyLibrary.generateDay(2,1234)');install(pg,s)
 for i in range(30):
  pg.keyboard.press('Backslash');pg.wait_for_function('()=>document.querySelector("#slip-popup").open');patron=lookup(pg)
  if pg.locator('#card-input').is_enabled():pg.locator('#card-input').fill(patron['name']);pg.locator('#card-input').press('Enter')
  pg.locator('#decision-input').fill('DENIED');pg.locator('#decision-input').press('Enter');pg.wait_for_function('()=>PennyLibrary.getState().stage==="waiting"')
  assert pg.evaluate('()=>{const d=PennyLibrary.getState().deck,k=d.map(p=>(p.correctTitle||p.title).replace(/[‘’]/g,"\'"));return new Set(k).size===k.length;}')
 s=state(pg);recent=set(s['recentTitleKeys']);s.update(index=len(s['deck']),completed=True,stage='summary',results=[{'index':i,'decision':'APPROVED','correct':True,'penny':1} for i in range(len(s['deck']))]);install(pg,s);pg.locator('#new-day').click();nextday=state(pg)
 assert not recent.intersection((p.get('correctTitle') or p['title']).replace('’',"'") for p in nextday['deck'])
 history=nextday['recentTitleKeys'];pg.reload();ready(pg);assert state(pg)['recentTitleKeys']==history
 # A legacy duplicate queue is repaired without touching the active card/draft.
 s=base.copy();s['deck'][0]['card']='001427';s['requestPolicyVersion']=0;s['draft']={'title':'The H','card':'','decision':'','renewName':''}
 s['deck'][1].update(title=s['deck'][0]['title'],correctTitle='',kind='ordinary');install(pg,s)
 assert state(pg)['deck'][0]['title']=='The House on Briar Lane' and state(pg)['draft']['title']=='The H' and state(pg)['deck'][1]['title']!='The House on Briar Lane'
 generated=pg.evaluate('''()=>{let unique=true,count=0,unknown=0;for(let seed=0;seed<500;seed++){const d=PennyLibrary.generateDay(3,seed);unique&&=new Set(d.map(p=>p.correctTitle||p.title)).size===d.length;for(const p of d){count++;if(p.kind==='unknown')unknown++;}}return{unique,count,unknown,rate:unknown/count,missingPool:PENNY_LIBRARY_DATA.unknownTitles.length,catalog:PENNY_LIBRARY_BOOKS.length};}''');assert generated['unique'] and .23<generated['rate']<.27 and generated['missingPool']>=50 and generated['catalog']==1001,generated
 assert not errors,errors;ctx.close();b.close()
report={'cardNumberOrFullNameUsesSameCardStatus':True,'wrongNameRejected':True,'nameDraftSurvivesReload':True,'approvalAfterNameLookup':True,'expiredCardCanRenewAfterNameLookup':True,'invalidCardNotMadeValidByName':True,'thirtyDenialsProduceUniqueReplacementRequests':True,'newDayExcludesRecentTitleHistory':True,'historySurvivesReload':True,'legacyUnseenDuplicatesRepairedWithoutChangingActiveDraft':True,'generatedRequests':generated,'pageErrors':errors}
(root/'review/request-variety.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
