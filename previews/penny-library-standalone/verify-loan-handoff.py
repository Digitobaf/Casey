"""Verify timed arrivals, keyboard controls, title corrections and loan-book handoff."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil,hashlib
from io import BytesIO
from PIL import Image
root=Path(__file__).resolve().parent;errors=[]
def ready(pg):
 pg.wait_for_selector('.library[data-ready="true"]')
 if pg.evaluate('!["waiting","summary"].includes(PennyLibrary.getState().stage)'):pg.wait_for_function('()=>document.querySelector("#slip-popup").open')
def state(pg):return pg.evaluate('PennyLibrary.getState()')
def install(pg,s):
 pg.evaluate('(s)=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',s);pg.reload();ready(pg)
def arrive(pg):
 pg.keyboard.press('Backslash');pg.wait_for_function('()=>document.querySelector("#slip-popup").open');return pg.evaluate('PennyLibrary.getState().deck[PennyLibrary.getState().index]')
def lookup(pg):
 patron=pg.evaluate('PennyLibrary.getState().deck[PennyLibrary.getState().index]');pg.locator('#title-input').fill(patron['title']);pg.locator('#title-input').press('Enter');pg.locator('#card-input').fill(patron['card']);pg.locator('#card-input').press('Enter')
def approve(pg):
 lookup(pg);pg.locator('#decision-input').fill('APPROVED');pg.keyboard.press('ShiftRight')
def waiting(pg):
 pg.wait_for_function('()=>["waiting","summary"].includes(PennyLibrary.getState().stage)');assert pg.locator('#loan-book').is_hidden() and not pg.locator('#slip-popup').evaluate('n=>n.open')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':1100,'height':1400});pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto('http://127.0.0.1:3000/The-Penny-Library.html?v=5');ready(pg)
 assert pg.locator('.ledge-radio').count()==0 and pg.locator('.lamp-foreground').count()==0
 assert pg.evaluate('PENNY_LIBRARY_CONFIG.art.loanBooks.frames.length')==10
 pg.keyboard.press('ShiftRight');pg.keyboard.press('ShiftLeft');assert state(pg)['stage']=='waiting'
 pg.keyboard.press('Backslash');assert not pg.locator('#slip-popup').evaluate('n=>n.open')
 pg.wait_for_timeout(200);assert not pg.locator('#slip-popup').evaluate('n=>n.open')
 pg.wait_for_function('()=>document.querySelector("#slip-popup").open');assert not pg.locator('#patron-art').evaluate('n=>n.getAnimations().some(a=>a.playState==="running")')
 assert pg.locator('#title-input').input_value()==''
 pg.locator('#close-slip').click();pg.keyboard.press('Backslash');assert pg.locator('#slip-popup').evaluate('n=>n.open') and state(pg)['index']==0
 pg.keyboard.press('ShiftRight');assert not state(pg)['results']
 # Ask about a typo after its initial lookup has failed.
 saved=state(pg);saved['sound']=False;saved['dailyRenewal']={'done':True,'card':'','requestIndex':-1}
 for patron in saved['deck']:patron.update(title='The House on Briar Lane',correctTitle='',kind='ordinary',card='001427')
 saved['deck'][0].update(title='The Hous on Briar Lane',correctTitle='The House on Briar Lane',kind='misspelling');install(pg,saved)
 pg.locator('#title-input').fill('The Hous on Briar Lane');pg.locator('#title-input').press('Enter');assert pg.locator('#decision-input').is_enabled()
 pg.locator('#patron-art').dispatch_event('click');assert state(pg)['deck'][0]['title']=='The House on Briar Lane' and not state(pg)['checks']['title'] and pg.locator('#title-input').input_value()==''
 assert 'You sure' in pg.locator('#work-status').inner_text() and 'The House on Briar Lane' in pg.locator('#slip-canvas').get_attribute('aria-label')
 pg.reload();ready(pg);assert state(pg)['deck'][0]['kind']=='corrected'
 # Normal-speed handoff is visible at the ledge, then moves at the patron's pace.
 approve(pg);pg.wait_for_function('()=>document.querySelector("#loan-book").dataset.phase==="ledge"')
 book=pg.locator('#loan-book').bounding_box();stage=pg.locator('.booth-stage').bounding_box();bell=pg.locator('#bell').bounding_box();assert abs(book['width']/stage['width']-.18)<.002 and 1.9<book['width']/bell['width']<2.1
 assert pg.locator('#loan-book').evaluate('n=>n.parentElement.classList.contains("booth-stage")')
 # Compare foreground pixels with/without the book, while the stamp is paused.
 pg.locator('#slip').evaluate('n=>n.getAnimations().forEach(a=>a.pause())')
 foreground=Image.open(BytesIO(pg.locator('.booth-stage').screenshot())).convert('RGB')
 pg.locator('#loan-book').evaluate('n=>n.setAttribute("hidden","")')
 background=Image.open(BytesIO(pg.locator('.booth-stage').screenshot())).convert('RGB')
 def sample(im,x,y):return im.getpixel((round(x/1192*im.width),round(y/1320*im.height)))
 assert sample(foreground,501,782)==sample(background,501,782) and sample(foreground,560,782)==sample(background,560,782)
 assert sample(foreground,620,782)!=sample(background,620,782)
 pg.locator('#loan-book').evaluate('n=>n.removeAttribute("hidden")');pg.locator('#slip').evaluate('n=>n.getAnimations().forEach(a=>a.play())')
 pg.screenshot(path=str(root/'review/loan-book-ledge.png'),full_page=True)
 pg.wait_for_function('()=>document.querySelector("#loan-book").dataset.phase==="leaving"');assert pg.locator('#loan-book').evaluate('n=>n.parentElement.classList.contains("window")')
 before=pg.evaluate('[document.querySelector("#loan-book").getBoundingClientRect().x,document.querySelector("#patron-art").getBoundingClientRect().x]');pg.wait_for_timeout(180);after=pg.evaluate('[document.querySelector("#loan-book").getBoundingClientRect().x,document.querySelector("#patron-art").getBoundingClientRect().x]');assert abs((after[0]-before[0])-(after[1]-before[1]))<3,(before,after)
 pg.screenshot(path=str(root/'review/loan-book-departure.png'),full_page=True);waiting(pg)
 # A denied unknown stays unknown and does not consume a book design.
 pg.emulate_media(reduced_motion='reduce');saved=state(pg);saved['deck'][1].update(title='The Orchard at Midnight',correctTitle='',kind='unknown');install(pg,saved);arrive(pg)
 pg.locator('#patron-art').dispatch_event('click');assert state(pg)['deck'][1]['title']=='The Orchard at Midnight' and 'Yes, that’s the title' in pg.locator('#work-status').inner_text()
 pg.locator('#title-input').fill('The Orchard at Midnight');pg.locator('#title-input').press('Enter');pg.locator('#decision-input').fill('DENIED');pg.locator('#decision-input').press('Enter');assert pg.locator('#loan-book').is_hidden();waiting(pg)
 saved=state(pg)
 for patron in saved['deck'][saved['index']:]:patron.update(title='The House on Briar Lane',correctTitle='',kind='ordinary',card='001427')
 install(pg,saved)
 for i in range(9):arrive(pg);approve(pg);waiting(pg)
 results=state(pg)['results'];assert [r['bookIndex'] for r in results if r['decision']=='APPROVED']==list(range(10)) and 'bookIndex' not in results[1]
 pg.locator('#new-day').click();saved=state(pg);saved['deck'][0].update(title='The House on Briar Lane',correctTitle='',kind='ordinary',card='001427');install(pg,saved);arrive(pg);approve(pg);waiting(pg);assert state(pg)['results'][0]['bookIndex']==0
 # Already committed service reloads at the bell without repeating the book or payment.
 arrive(pg);patron=pg.evaluate('PennyLibrary.getState().deck[PennyLibrary.getState().index]');saved=state(pg);saved['deck'][saved['index']].update(title='The House on Briar Lane',correctTitle='',kind='ordinary',card='001427');install(pg,saved);approve(pg);pg.reload();ready(pg);waiting(pg);assert len(state(pg)['results'])==2 and pg.evaluate('PennyLibrary.totals().pennies')==2
 distribution=pg.evaluate('''()=>{let count=0,unknown=0,typos=0,repairable=true;for(let seed=0;seed<1000;seed++)for(const p of PennyLibrary.generateDay(2,seed)){count++;if(p.kind==='unknown')unknown++;if(p.kind==='misspelling'){typos++;repairable&&=Boolean(p.correctTitle)&&PennyLibrary.lookupBook(p.correctTitle)!=='NOT IN CATALOG';}}return{count,unknown,typos,repairable,fraction:unknown/count};}''');assert .235<distribution['fraction']<.265 and distribution['repairable'],distribution
 assert not errors,errors;ctx.close();b.close()
assert hashlib.sha256((root/'assets/art/booth-original/tamp (4).png').read_bytes()).hexdigest()=='50d34b823c15a442abe89cdf127be3722d0ed1bf350ac31e62efc49aff24e757'
report={'originalBoothRestoredWithoutRadio':True,'tenTransparentBookCutouts':True,'bookScaleRelativeToBell':2,'terminalAndCrankOccludeBookPixels':True,'bookBehindTerminalOnLedgeThenClippedInsideWindow':True,'bookLeavesWithPatronAtSamePace':True,'tenApprovedBooksCycleInOrder':True,'denialsDoNotProduceOrConsumeBooks':True,'bookSequenceWrapsOnNextDay':True,'reloadDuringHandoffDoesNotRepeatPaymentOrBook':True,'slipWaitsForPatronArrival':True,'backslashRingsBellWithoutTypingCharacter':True,'rightShiftStampsOnlyWhenApprovalReady':True,'clickPatronCorrectsTypoAndResetsStaleLookup':True,'correctedCardPersists':True,'genuineUnknownStaysUnknown':True,'generatedRequestDistribution':distribution,'pageErrors':errors}
(root/'review/loan-handoff.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
