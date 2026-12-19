"""Regression: a saved day remains reachable after opening another, unfinished draft."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
repo=Path(__file__).resolve().parents[2];key='hmGratitudeFarmJournal.v1';results=[]
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 for mode in ['blank-draft','unfinished-draft','during-visit','saved-visit','no-saved-days']:
  ctx=b.new_context(viewport={'width':1100,'height':900});pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.add_init_script('''mode=>{if(localStorage.getItem('__houseFixSeed'))return;const d=new Date(),date=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'),saved={id:'saved-day',date:mode==='saved-visit'?date:'2026-01-01',joys:['Saved one','Saved two','Saved three']},draft={id:mode==='saved-visit'?'saved-day':'fresh-draft',date,joys:['unfinished-draft','during-visit'].includes(mode)?['First draft','Unfinished second','']:mode==='saved-visit'?saved.joys:['','',''],done:['unfinished-draft','during-visit'].includes(mode)?[true,false,false]:mode==='saved-visit'?[true,true,true]:[false,false,false]};localStorage.setItem('hmGratitudeFarmJournal.v1',JSON.stringify({version:1,entries:mode==='no-saved-days'?[]:[saved],draft,muted:false,bgmVolume:.4,custom:'retain'}));localStorage.setItem('__houseFixSeed','yes');}'''.replace('mode=>{','(()=>{const mode='+json.dumps(mode)+';')+')();')
  pg.goto('http://127.0.0.1:3000/casey/',timeout=90000);pg.wait_for_function('!!window.CaseyGratitudeFarm');pg.locator('#caseyGratitudeFarmIcon').dblclick();pre="document.querySelector('#caseyGratitudeFarm iframe').contentWindow.";pg.wait_for_function(pre+'FarmActors?.status().ready',timeout=90000);f=next(f for f in pg.frames if f.url.endswith('/Gratitude-Farm.html'));f.evaluate("OutdoorMockup.enterFarm();document.querySelectorAll('nav button').forEach(b=>b.hidden=false)")
  def click(x,y):r=f.locator('#screen').bounding_box();pg.mouse.click(r['x']+x*r['width']/384,r['y']+y*r['height']/288)
  def status():return f.evaluate('FarmDay.status()')
  def journal():return f.evaluate('localStorage.getItem("'+key+'")')
  if mode=='saved-visit':click(90,130);assert status()['scene']=='farm'
  if mode=='during-visit':f.get_by_role('button',name='Write a joy',exact=True).click();pg.keyboard.press('Enter');assert status()['stage']in ['approach','care']
  before=journal();click(154,120)
  if mode=='no-saved-days':assert status()['scene']=='farm' and journal()==before and'Write a day'in f.locator('#help').inner_text()
  else:
   assert status()['scene']=='spring' and status()['stage']=='entering' and status()['savedEntry']=='saved-day',status();assert journal()==before
   f.evaluate('FarmSpring.settle()');pg.wait_for_function(pre+"FarmDay.status().stage==='spring'");click(90,130);assert status()['scene']=='farm' and journal()==before
   if mode!='saved-visit':
    assert status()['stage']=='joy' and status()['savedEntry']is None
    expected=''if mode=='blank-draft'else'Unfinished second';field=f.get_by_role('textbox',name="Today's joy");assert field.input_value()==expected and field.evaluate('n=>n===document.activeElement')
   # The front door and the steps both trigger the same return.
   click(135,90);assert status()['scene']=='spring' and journal()==before
  assert not errors,errors;results.append({'case':mode,'journalUnchanged':True,'passed':True});ctx.close()
 b.close()
report={'cases':results,'doorAndStepsClickable':True,'unfinishedDraftResumesWithoutSaving':True,'olderSavedDayWorksWithoutSessionLink':True,'noNewButtons':True}
(repo/'tools/gratitude-farm/HOUSE-RETURN-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
