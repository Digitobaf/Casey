"""Use real diary keys against saved fixtures; protect drafts and failed writes."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
repo=Path(__file__).resolve().parents[2];key='hmGratitudeFarmJournal.v1';errors=[]
seed='''if(!localStorage.getItem('__deleteFixture')){const d=new Date(),date=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');localStorage.setItem('hmGratitudeFarmJournal.v1',JSON.stringify({version:1,muted:false,bgmVolume:.6,custom:'retain',lastEntryId:'latest',entries:[{id:'older',date:'2026-01-01',joys:['Older one','Older two','Older three']},{id:'middle',date:'2026-01-01',joys:['Middle one','Middle two','Middle three']},{id:'latest',date,joys:['Latest one','Latest two','Latest three']}],draft:{id:'wip',date,joys:['Draft one','Draft two',''],done:[true,false,false]}}));localStorage.setItem('__deleteFixture','yes');localStorage.setItem('__unrelated_delete_test','retain');}'''
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1100,'height':900});pg.add_init_script(seed);pg.on('pageerror',lambda e:errors.append(str(e)))
 def open_farm():
  pg.goto('http://127.0.0.1:3000/casey/',timeout=90000);pg.wait_for_function('!!window.CaseyGratitudeFarm');pg.locator('#caseyGratitudeFarmIcon').dblclick();prefix="document.querySelector('#caseyGratitudeFarm iframe').contentWindow.";pg.wait_for_function(prefix+'FarmActors?.status().ready',timeout=90000);f=next(f for f in pg.frames if f.url.endswith('/Gratitude-Farm.html'));f.evaluate("OutdoorMockup.enterFarm();document.querySelectorAll('nav button').forEach(b=>b.hidden=false)");return f
 f=open_farm()
 def book():return f.evaluate('JSON.parse(localStorage.getItem("'+key+'"))')
 def status():return f.evaluate('FarmDay.status()')
 def press(s):f.locator('#screen').press(s)
 def diary():f.get_by_role('button',name='Diary',exact=True).click();assert status()['stage']=='viewDiary'
 def remove():press('Delete');assert status()['diaryView']['confirmingDelete'];press('Enter');assert status()['diaryView']['confirmingDelete']is None
 initial=book();draft=initial['draft'];buttons=f.locator('button').count();diary();assert status()['diaryView']['entryId']=='latest'
 press('Delete');assert status()['diaryView']['confirmingDelete']=='latest';assert book()==initial
 f.get_by_role('button',name='Minimize Gratitude Farm',exact=True).press('Enter');pg.wait_for_function("CaseyGratitudeFarm.status().mode==='minimized'");assert book()==initial;pg.locator('#caseyGratitudeFarmTask').click();assert status()['diaryView']['confirmingDelete']=='latest'
 f.locator('#screen').screenshot(path='/tmp/farm-delete-confirmation.png')
 press('ArrowLeft');assert status()['diaryView']['entryId']=='latest'
 press('Escape');assert status()['stage']=='viewDiary' and status()['diaryView']['confirmingDelete']is None and book()==initial
 press('ArrowLeft');assert status()['diaryView']['entryId']=='middle';remove();assert[a['id']for a in book()['entries']]==['older','latest'];assert book()['draft']==draft and book()['custom']=='retain' and book()['bgmVolume']==.6
 # The removal persists across a real reload and selecting another saved day.
 pg.reload();pg.wait_for_function('!!window.CaseyGratitudeFarm');pg.locator('#caseyGratitudeFarmIcon').dblclick();pg.wait_for_function("document.querySelector('#caseyGratitudeFarm iframe').contentWindow.FarmActors?.status().ready",timeout=90000);f=next(f for f in pg.frames if f.url.endswith('/Gratitude-Farm.html'));f.evaluate("OutdoorMockup.enterFarm();document.querySelectorAll('nav button').forEach(b=>b.hidden=false)");diary();assert[a['id']for a in book()['entries']]==['older','latest']
 # A failed storage write must not remove the entry in memory or on disk.
 before=book();f.evaluate('''()=>{window.originalSetItem=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='hmGratitudeFarmJournal.v1')throw new DOMException('Full','QuotaExceededError');return originalSetItem.call(this,k,v);};}''');remove();assert book()==before and[a['id']for a in status()['entries']]==['older','latest'];assert 'still here'in f.locator('#help').inner_text();f.evaluate('()=>{Storage.prototype.setItem=originalSetItem;}')
 press('ArrowLeft');remove();assert[a['id']for a in book()['entries']]==['latest'];remove();assert book()['entries']==[] and book()['draft']==draft and'lastEntryId'not in book();press('Delete');assert status()['diaryView']['confirmingDelete']is None
 assert f.locator('button').count()==buttons
 press('Escape');press('Enter') if status()['stage']=='watering' else None
 field=f.get_by_role('textbox',name="Today's joy");field.fill('Keep this draft');field.press('Home');field.press('Delete');assert field.input_value()=='eep this draft' and book()['entries']==[]
 # Delete the currently saved day without stopping Pete's hot-spring stay.
 f.evaluate('''()=>{const key='hmGratitudeFarmJournal.v1',book=JSON.parse(localStorage.getItem(key)),entry={id:'completed',date:book.draft.date,joys:['A','B','C'],savedAt:new Date().toISOString()};book.entries=[entry];book.lastEntryId=entry.id;book.draft={...entry,done:[true,true,true]};localStorage.setItem(key,JSON.stringify(book));}''')
 pg.reload();pg.wait_for_function('!!window.CaseyGratitudeFarm');pg.locator('#caseyGratitudeFarmIcon').dblclick();pg.wait_for_function("document.querySelector('#caseyGratitudeFarm iframe').contentWindow.FarmActors?.status().ready",timeout=90000);f=next(f for f in pg.frames if f.url.endswith('/Gratitude-Farm.html'));f.evaluate("OutdoorMockup.enterFarm();document.querySelectorAll('nav button').forEach(b=>b.hidden=false)");assert status()['scene']=='spring' and status()['savedEntry']=='completed'
 diary();remove();assert status()['scene']=='spring' and status()['savedEntry']is None and book()['entries']==[] and book()['draft']['joys']==['','',''] and book()['draft']['done']==[False]*3;press('Escape');assert status()['stage']=='spring'
 # Reviewing three unsaved joys is not a deletable saved day.
 f.evaluate('''()=>{const key='hmGratitudeFarmJournal.v1',book=JSON.parse(localStorage.getItem(key));book.draft={...book.draft,id:'review-only',joys:['Not saved A','Not saved B','Not saved C'],done:[true,true,true]};localStorage.setItem(key,JSON.stringify(book));}''')
 pg.reload();pg.wait_for_function('!!window.CaseyGratitudeFarm');pg.locator('#caseyGratitudeFarmIcon').dblclick();pg.wait_for_function("document.querySelector('#caseyGratitudeFarm iframe').contentWindow.FarmActors?.status().ready",timeout=90000);f=next(f for f in pg.frames if f.url.endswith('/Gratitude-Farm.html'));f.evaluate("OutdoorMockup.enterFarm();document.querySelectorAll('nav button').forEach(b=>b.hidden=false)");assert status()['stage']=='diaryMenu';press('ArrowDown');press('Enter');before=book();assert status()['stage']=='viewDiary';press('Delete');assert status()['diaryView']['confirmingDelete']is None and book()==before
 assert pg.evaluate("localStorage.getItem('__unrelated_delete_test')")=='retain';assert not errors,errors;b.close()
report={'deleteRequiresExplicitEnter':True,'escapeCancelsWithoutWrites':True,'navigationCannotChangePendingTarget':True,'onlySelectedIdRemovedIncludingSameDateEntries':True,'deletionPersistsAfterReload':True,'unrelatedDraftAndPreferencesRetained':True,'failedWriteRetainsEntryInMemoryAndStorage':True,'emptyDiarySafe':True,'noNewButtons':True,'windowControlEnterDoesNotDelete':True,'typingDeleteStillEditsText':True,'deletingCompletedDayClearsOnlyItsMatchingDraft':True,'hotSpringStayContinues':True,'unsavedReviewNotDeletable':True,'unrelatedStorageRetained':True,'noPageErrors':True}
(repo/'tools/gratitude-farm/DELETE-DAYS-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
