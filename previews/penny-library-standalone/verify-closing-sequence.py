"""Verify closing sound order, rotation, cancellation, stable stamping and end-scene layers."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
from io import BytesIO
import json,shutil,hashlib
root=Path(__file__).resolve().parent;errors=[];sequences=[]
files={p.stat().st_size:p.name for p in (root/'assets/sounds/closing').glob('*.mp3')}
instrument='''window.__closingTrace=[];window.__fastClosing=false;const names=FILE_NAMES,decoded=new WeakMap(),decode=BaseAudioContext.prototype.decodeAudioData;BaseAudioContext.prototype.decodeAudioData=function(bytes,...args){const name=names[bytes.byteLength];return decode.call(this,bytes,...args).then(buffer=>{if(name)decoded.set(buffer,name);return buffer;});};const start=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...args){const name=decoded.get(this.buffer);if(name){const row={name,at:performance.now(),end:null,fast:__fastClosing,teaHidden:document.querySelector('#end-of-day-tea').hidden};__closingTrace.push(row);this.addEventListener('ended',()=>row.end=performance.now(),{once:true});if(__fastClosing)return start.call(this,args[0]||0,args[1]||0,.025);}return start.apply(this,args);};'''.replace('FILE_NAMES',json.dumps(files))
def ready(pg):
 pg.wait_for_selector('.library[data-ready="true"]')
 if pg.evaluate('!["waiting","summary"].includes(PennyLibrary.getState().stage)'):pg.wait_for_function('()=>document.querySelector("#slip-popup").open')
def state(pg):return pg.evaluate('PennyLibrary.getState()')
def last_patron(pg,fast):
 s=state(pg);s.update(index=9,results=[{'index':i,'decision':'APPROVED','correct':True,'penny':1} for i in range(9)],completed=False,stage='title',sound=True,checks={'title':False,'card':False},draft={'title':'','card':'','decision':'','renewName':''});s['dailyRenewal']={'done':True,'card':'','requestIndex':-1}
 title=pg.evaluate('PENNY_LIBRARY_BOOKS.find(b=>PennyLibrary.lookupBook(b.title)==="AVAILABLE").title');s['deck'][9].update(title=title,correctTitle='',kind='ordinary',card='001427');pg.evaluate('(s)=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',s);pg.reload();ready(pg);pg.evaluate('v=>window.__fastClosing=v',fast)
 pg.locator('#title-input').fill(title);pg.locator('#title-input').press('Enter');pg.locator('#card-input').fill('001427');pg.locator('#card-input').press('Enter');pg.locator('#decision-input').fill('APPROVED');before=pg.locator('.booth-stage').bounding_box();pg.keyboard.press('ShiftRight');pg.wait_for_function('()=>PennyLibrary.getState().stage==="served"');after=pg.locator('.booth-stage').bounding_box();assert abs(before['y']-after['y'])<.5 and abs(before['x']-after['x'])<.5
 assert pg.locator('#slip').evaluate('n=>n.getAnimations().length')==0
 pg.wait_for_function('()=>PennyLibrary.getState().stage==="summary"');final=pg.locator('.booth-stage').bounding_box();assert abs(before['y']-final['y'])<.5
 pg.wait_for_function('()=>window.__closingTrace.length>0')
def wait_complete(pg):pg.wait_for_function('()=>PennyLibrary.getState().closingAudio?.status==="complete"',timeout=20000)
def trace(pg):return pg.evaluate('window.__closingTrace')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':900,'height':1100});ctx.add_init_script(instrument);pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto('http://127.0.0.1:3000/The-Penny-Library.html?v=11');ready(pg)
 assert pg.locator('#closing-doors').is_hidden() and pg.locator('#end-of-day-tea').is_hidden()
 last_patron(pg,False);assert pg.locator('#end-of-day-tea').is_hidden();wait_complete(pg);first=trace(pg);assert first[0]['teaHidden'] and not first[1]['teaHidden'] and not first[2]['teaHidden'];assert [r['name'] for r in first]==['close 1.mp3','close 2.mp3','close 3 a.mp3'] and all(r['end'] and not r['fast'] for r in first)
 assert first[1]['at']>=first[0]['end']-5 and first[2]['at']>=first[1]['end']-5;sequences.append([r['name'] for r in first]);assert state(pg)['closingCursor']==1
 assert pg.locator('#closing-doors').is_visible() and pg.locator('#end-of-day-tea').is_visible()
 assert pg.locator('#new-day').evaluate('n=>n.parentElement.classList.contains("booth-stage")')
 assert pg.locator('#summary').evaluate('n=>getComputedStyle(n).backgroundColor')=='rgba(0, 0, 0, 0)'
 # Evening pixels remain visible through the actual transparent panes.
 pg.wait_for_function('()=>document.querySelector(".window").dataset.timeOfDay==="Evening"');pg.evaluate('async()=>{const i=new Image();i.src=PENNY_LIBRARY_CONFIG.art.closingDoors.src;await i.decode()}')
 with_doors=Image.open(BytesIO(pg.locator('.window').screenshot())).convert('RGB');pg.locator('#closing-doors').evaluate('n=>n.hidden=true');without_doors=Image.open(BytesIO(pg.locator('.window').screenshot())).convert('RGB');pg.locator('#closing-doors').evaluate('n=>n.hidden=false')
 def sample(im,x,y):
  u=(-.008+(x-50)/1214*1.016)*im.width;v=(-.018+(y-62)/1075*1.018)*im.height;return im.getpixel((round(u),round(v)))
 assert max(abs(a-b) for a,b in zip(sample(with_doors,940,550),sample(without_doors,940,550)))<=3
 assert sample(with_doors,655,550)!=sample(without_doors,655,550)
 # The additional contact shadow visibly affects the counter beneath the saucer.
 with_shadow=Image.open(BytesIO(pg.locator('#end-of-day-tea').screenshot())).convert('RGB');pg.locator('.tea-shadow-soft,.tea-shadow-contact').evaluate_all('ns=>ns.forEach(n=>n.style.visibility="hidden")');without_shadow=Image.open(BytesIO(pg.locator('#end-of-day-tea').screenshot())).convert('RGB');pg.locator('.tea-shadow-soft,.tea-shadow-contact').evaluate_all('ns=>ns.forEach(n=>n.style.visibility="")')
 x=with_shadow.width//2;y=round(with_shadow.height*.99);assert sum(with_shadow.getpixel((x,y)))<sum(without_shadow.getpixel((x,y)))-10
 pg.reload();ready(pg);assert not trace(pg) and state(pg)['closingCursor']==1
 for i in range(1,6):
  pg.locator('#new-day').click();assert pg.locator('#closing-doors').is_hidden() and pg.locator('#end-of-day-tea').is_hidden();last_patron(pg,True);wait_complete(pg);rows=trace(pg);assert [r['name'] for r in rows]==['close 1.mp3','close 2.mp3','close 3 '+('abcde'[i%5])+'.mp3'];sequences.append([r['name'] for r in rows]);assert state(pg)['closingCursor']==i+1
 # Starting another day stops the current clip and never starts phase 2.
 pg.locator('#new-day').click();last_patron(pg,False);pg.locator('#new-day').click();pg.wait_for_timeout(200);assert len(trace(pg))==1 and not state(pg)['completed'] and state(pg)['closingCursor']==7
 # Muting cancels, and unmuting never starts the queued later phases.
 last_patron(pg,False);pg.locator('#sound').click();pg.wait_for_timeout(150);pg.locator('#sound').click();pg.wait_for_timeout(150);assert len(trace(pg))==1 and state(pg)['closingCursor']==8
 # Reloading during phase 1 retains the selected variant/cursor, without replay.
 pg.locator('#new-day').click();last_patron(pg,False);pg.reload();ready(pg);assert not trace(pg) and state(pg)['closingCursor']==9 and state(pg)['closingAudio']['day']==state(pg)['day']
 assert not errors,errors;ctx.close();b.close()
assert hashlib.sha256((root/'assets/art/booth-original/tamp (4).png').read_bytes()).hexdigest()=='50d34b823c15a442abe89cdf127be3722d0ed1bf350ac31e62efc49aff24e757'
report={'firstSequenceActuallyPlaysInFullWithoutOverlap':True,'closingSequences':sequences,'fiveFinalClipsRotateThenWrap':True,'cursorPersistsAcrossNewDayAndReload':True,'reloadDuringClosingDoesNotReplay':True,'newDayAndMuteCancelRemainingPhases':True,'stampHasNoPaperBounceOrSceneShift':True,'endTotalsAreOnTerminalWithNoWindowPopup':True,'teaHasVisibleContactShadow':True,'eveningViewVisibleThroughPanes':True,'doorsAndTeaClearOnNewDay':True,'originalBoothUnchanged':True,'pageErrors':errors}
(root/'review/closing-sequence.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
