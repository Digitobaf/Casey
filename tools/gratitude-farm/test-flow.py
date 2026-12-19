"""Native typing/paste and real building clicks without re-logging the saved day."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
repo=Path(__file__).resolve().parents[2];key='hmGratitudeFarmJournal.v1';errors=[]
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':1100,'height':900},permissions=['clipboard-read','clipboard-write']);pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto('http://127.0.0.1:3000/casey/',timeout=90000);pg.wait_for_function('!!window.CaseyGratitudeFarm');pg.locator('#caseyGratitudeFarmIcon').dblclick();pre="document.querySelector('#caseyGratitudeFarm iframe').contentWindow."
 pg.wait_for_function(pre+'FarmActors?.status().ready',timeout=90000);f=next(f for f in pg.frames if f.url.endswith('/Gratitude-Farm.html'));f.evaluate("OutdoorMockup.enterFarm();document.querySelectorAll('nav button').forEach(b=>b.hidden=false)")
 def state():return f.evaluate('FarmDay.status()')
 def wait(expr,timeout=30000):pg.wait_for_function(pre+expr,timeout=timeout)
 def click(x,y):r=f.locator('#screen').bounding_box();pg.mouse.click(r['x']+x*r['width']/384,r['y']+y*r['height']/288)
 def journal():return f.evaluate('localStorage.getItem("'+key+'")')
 field=f.get_by_role('textbox',name="Today's joy");buttons=f.locator('button').count()
 assert state()['stage']=='watering';pg.keyboard.type('A quiet cup of tea');assert field.input_value()=='A quiet cup of tea' and state()['stage']=='joy'
 assert json.loads(journal())['draft']['joys'][0]=='A quiet cup of tea'
 pg.keyboard.press('Enter');wait("FarmDay.status().stage==='joy'&&"+pre+"FarmDay.status().joyIndex===1")
 assert field.evaluate('n=>n===document.activeElement');pg.keyboard.type('Sun through the window');assert field.input_value()=='Sun through the window'
 # Native keyboard editing/paste keeps all characters and spaces after focus returns.
 pg.keyboard.press('Control+A');pg.keyboard.press('Escape');f.evaluate("async()=>{await navigator.clipboard.writeText('A pasted thought');}");pg.keyboard.press('Control+V');assert field.input_value()=='A pasted thought'
 pg.keyboard.press('Enter')
 # The next automatic prompt must not take focus from another Casey program.
 pg.evaluate("()=>{const n=document.createElement('input');n.id='other-app-fixture';n.style.cssText='position:fixed;right:0;top:0;z-index:999999';document.body.append(n);n.focus();}");pg.keyboard.type('Other app')
 wait("FarmDay.status().stage==='joy'&&"+pre+"FarmDay.status().joyIndex===2");assert pg.evaluate("document.activeElement.id==='other-app-fixture'");pg.keyboard.type(' still focused');assert pg.locator('#other-app-fixture').input_value()=='Other app still focused'
 click(180,240);pg.keyboard.type('A friend checked in');assert field.input_value()=='A friend checked in'
 f.get_by_role('button',name='Diary',exact=True).click();f.locator('#screen').press('Escape');assert field.evaluate('n=>n===document.activeElement');pg.keyboard.type(' today');assert field.input_value()=='A friend checked in today'
 pg.keyboard.press('Enter');wait("FarmDay.status().stage==='diaryMenu'");f.get_by_role('button',name='Write in diary',exact=True).click();wait("FarmDay.status().stage==='spring'",30000)
 saved=journal();entry=state()['savedEntry'];assert len(json.loads(saved)['entries'])==1
 for turn in range(2):
  # Water and dirt outside the hut do not navigate.
  click(340,50);assert state()['scene']=='spring'
  click(90,130);assert state()['scene']=='farm' and state()['stage']=='spring' and state()['savedEntry']==entry and field.is_hidden();assert journal()==saved
  assert f.evaluate('(()=>{const p=OutdoorMockup.status().farmer;return OutdoorMockup.allowed(p.x,p.y)})()')
  pg.keyboard.type('no new joy');assert field.is_hidden() and journal()==saved
  f.locator('#screen').press('ArrowRight',delay=150);assert state()['scene']=='farm' and journal()==saved
  if turn==0:
   dog=next(a for a in f.evaluate('FarmActors.status().animals')if a['id']=='dog');click(dog['x'],dog['y']-7);wait("FarmDay.status().stage==='dogLoved'",10000);wait("FarmDay.status().stage==='spring'",5000);assert journal()==saved and state()['scene']=='farm'
  click(135,90);assert state()['scene']=='spring' and state()['stage']=='entering' and state()['savedEntry']==entry;assert journal()==saved
  assert f.evaluate("FarmSpring.status().phase==='arrival'||FarmSpring.status().phase==='approach'")
  wait("FarmDay.status().stage==='spring'",30000);assert journal()==saved
 assert f.evaluate('FarmWater.status().version')==4 and f.evaluate('FarmWater.status().frames')>20
 events=f.evaluate('OutdoorMockup.status().audioEvents');assert events.count('spring_ambience')==3 and events.count('farm_theme')==3,events
 assert f.locator('button').count()==buttons
 # Starting a genuinely new entry still requires its explicit existing control.
 f.get_by_role('button',name='New entry',exact=True).click();assert state()['stage']=='watering';draft=journal();click(135,90);assert state()['scene']=='spring' and journal()==draft and len(json.loads(journal())['entries'])==1
 assert not errors,errors;b.close()
report={'firstTypingKeyStartsJoyWithoutLoss':True,'nativeSpacesAndPastePreserved':True,'nextPromptFocusesAutomatically':True,'otherProgramKeepsFocus':True,'diaryReturnResumesTyping':True,'threeJoysStillSaveNormally':True,'hutReturnsToFarm':True,'farmhouseReturnsToSpring':True,'twoRoundTripsWithoutJournalWrites':True,'savedEntryAndDraftUnchangedDuringVisits':True,'noExtraButtons':True,'farmVisitAllowsWalkingAndDogLoveWithoutLogging':True,'originalSpringEntranceReplays':True,'musicSwitchesOncePerTrip':True,'waterAnimationKept':True,'houseReturnsUsingSavedDayWithoutSavingNewDraft':True,'explicitNewEntryStillWorks':True,'noPageErrors':True}
(repo/'tools/gratitude-farm/FLOW-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
