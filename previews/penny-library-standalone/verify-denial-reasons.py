"""Check the two supplied denial cycles, strict decline reasons and save continuity."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
root=Path(__file__).resolve().parent;errors=[];played=[]
names={}
for kind,folder in [('notInCatalog','not-in-catalog'),('checkedOut','checked-out')]:
 for p in (root/'assets/sounds'/folder).glob('*.mp3'):names[p.stat().st_size]={'kind':kind,'name':p.name}
instrument=r'''window.__reasonSounds=[];window.__fastReasons=true;const names=NAMES,map=new WeakMap(),decode=BaseAudioContext.prototype.decodeAudioData;BaseAudioContext.prototype.decodeAudioData=function(bytes,...a){const spec=names[bytes.byteLength];return decode.call(this,bytes,...a).then(buffer=>{if(spec)map.set(buffer,spec);return buffer;});};const start=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){const spec=map.get(this.buffer);if(spec){const row={...spec,ended:false};__reasonSounds.push(row);this.addEventListener('ended',()=>row.ended=true,{once:true});if(__fastReasons)return start.call(this,0,0,.025);}return start.apply(this,a);};'''.replace('NAMES',json.dumps(names))
def ready(pg):pg.wait_for_selector('.library[data-ready="true"]')
def state(pg):return pg.evaluate('PennyLibrary.getState()')
def install(pg,s):pg.evaluate('s=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',s);pg.reload();ready(pg)
def request(pg,kind,index):
 s=state(pg);title=pg.evaluate('(p)=>{const options=p.kind==="notInCatalog"?PENNY_LIBRARY_DATA.unknownTitles:p.kind==="checkedOut"?PENNY_LIBRARY_DATA.checkedOutTitles.filter(t=>PennyLibrary.lookupBook(t)==="CHECKED OUT"):PENNY_LIBRARY_BOOKS.filter(b=>PennyLibrary.lookupBook(b.title)==="AVAILABLE").map(b=>b.title);return options[p.index]}',{'kind':kind,'index':index});s.update(stage='waiting',sound=True,completed=False,checks={'title':False,'card':False},draft={'title':'','card':'','decision':'','renewName':''},dailyRenewal={'done':True,'card':'','requestIndex':-1});s['deck'][s['index']].update(title=title,correctTitle='',kind='unknown' if kind=='notInCatalog' else 'ordinary',card='001427');install(pg,s);pg.keyboard.press('Backslash');pg.wait_for_function('()=>document.querySelector("#slip-popup").open');person=state(pg)['deck'][state(pg)['index']];pg.locator('#title-input').fill(person['title']);pg.locator('#title-input').press('Enter');return person
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':900,'height':1100},reduced_motion='reduce');ctx.add_init_script(instrument);pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto('http://127.0.0.1:3000/The-Penny-Library.html?v=21');ready(pg);assert pg.evaluate('!PENNY_LIBRARY_CONFIG.sounds.denied')
 lengths=pg.evaluate('({notInCatalog:PENNY_LIBRARY_CONFIG.sounds.notInCatalog.length,checkedOut:PENNY_LIBRARY_CONFIG.sounds.checkedOut.length})');assert lengths=={'notInCatalog':5,'checkedOut':5}
 for kind in ['notInCatalog','checkedOut']:
  expected=pg.evaluate('k=>PENNY_LIBRARY_CONFIG.sounds[k]',kind)
  for i in range(6):
   request(pg,kind,i);before=state(pg)['reasonCursors'].copy();pg.evaluate('v=>__fastReasons=v',i!=0);pg.locator('#decision-input').fill('DENIED');pg.locator('#decision-input').press('Enter');pg.wait_for_function('()=>PennyLibrary.getState().stage==="waiting"');rows=pg.evaluate('__reasonSounds');assert len(rows)==1 and rows[0]['ended'] and rows[0]['kind']==kind;assert rows[0]['name'] in __import__('urllib.parse',fromlist=['unquote']).unquote(expected[i%5]);assert state(pg)['results'][-1]['denialKind']==kind and state(pg)['results'][-1]['denialSoundIndex']==i%5;assert state(pg)['reasonCursors'][kind]==before[kind]+1;played.append(rows[0])
 cursors=state(pg)['reasonCursors'];pg.reload();ready(pg);assert not pg.evaluate('__reasonSounds') and state(pg)['reasonCursors']==cursors
 # The next day retains both independent cursors.
 s=state(pg);s.update(completed=True,stage='summary',index=len(s['deck']),results=[{'index':i,'decision':'APPROVED','correct':True,'penny':1} for i in range(len(s['deck']))]);install(pg,s);pg.locator('#new-day').click();assert state(pg)['reasonCursors']==cursors
 # Available books cannot be declined; expired cards require renewal.
 person=request(pg,'available',0);pg.locator('#card-input').fill(person['card']);pg.locator('#card-input').press('Enter');count=len(state(pg)['results']);pg.locator('#decision-input').fill('DENIED');pg.locator('#decision-input').press('Enter');assert len(state(pg)['results'])==count and not pg.evaluate('__reasonSounds')
 s=state(pg);s['deck'][s['index']]['card']='004892';s['checks']={'title':True,'card':True};s['stage']='decision';s['draft'].update(decision='',card='004892');s['renewedCards']=[];install(pg,s);assert 'DENIED' not in pg.locator('#decision-input').get_attribute('placeholder');pg.locator('#decision-input').fill('DENIED');pg.locator('#decision-input').press('Enter');assert len(state(pg)['results'])==count and not pg.evaluate('__reasonSounds');pg.locator('#decision-input').fill('RENEW');pg.locator('#decision-input').press('Enter');assert pg.locator('#renew-name-input').is_enabled()
 assert not errors,errors;ctx.close();b.close()
report={'notInCatalogFiles':5,'checkedOutFiles':5,'reasonSpecificClipsPlayInOrderAndWrap':True,'firstClipOfEachSetActuallyPlayedInFull':True,'independentCursorsSurviveReloadAndNewDay':True,'reloadDoesNotReplayResponse':True,'generalDenialLinesRemoved':True,'onlyMissingOrCheckedOutBooksCanBeDeclined':True,'expiredCardsUseRenewal':True,'played':played,'pageErrors':errors}
(root/'review/denial-reasons.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
