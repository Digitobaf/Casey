"""Play supplied confirmation recordings and verify correction after each cue."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
root=Path(__file__).resolve().parent;errors=[]
instrument='''window.__questionSounds=[];const start=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){if(this.buffer?.duration>1.3){const row={duration:this.buffer.duration,ended:false,running:this.context.state==='running'};__questionSounds.push(row);this.addEventListener('ended',()=>row.ended=true,{once:true});}return start.apply(this,a);};'''
def ready(pg):pg.wait_for_selector('.library[data-ready="true"]');pg.wait_for_function('()=>document.querySelector("#slip-popup").open')
def state(pg):return pg.evaluate('PennyLibrary.getState()')
def install(pg,s):pg.evaluate('(s)=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',s);pg.reload();ready(pg)
def ask(pg,cursor):
 pg.locator('#patron-art').click();assert state(pg)['confirmCursor']==cursor;assert pg.locator('#title-input').is_disabled();assert 'You sure' in pg.locator('#work-status').inner_text()
def finish(pg):pg.wait_for_function('()=>document.querySelector("#title-input").disabled===false',timeout=10000)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':900,'height':1100},reduced_motion='reduce');ctx.add_init_script(instrument);pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto('http://127.0.0.1:3000/The-Penny-Library.html?v=5');pg.wait_for_selector('.library[data-ready="true"]')
 s=state(pg);s.update(stage='title',sound=True,confirmCursor=0);s['deck'][0].update(patronId='emma-powell',name='Emma Powell',art=9,title='The Hous on Briar Lane',correctTitle='The House on Briar Lane',kind='misspelling',card='001427');install(pg,s)
 ask(pg,1);assert state(pg)['deck'][0]['title']=='The Hous on Briar Lane'
 pg.locator('#patron-art').click();pg.keyboard.press('Backslash');pg.keyboard.press('ShiftRight');assert state(pg)['confirmCursor']==1 and not state(pg)['results']
 finish(pg);assert state(pg)['deck'][0]['title']=='The House on Briar Lane'
 ask(pg,2);finish(pg);assert state(pg)['deck'][0]['title']=='The House on Briar Lane'
 first_two=pg.evaluate('__questionSounds');assert len(first_two)==2 and all(r['ended'] and r['running'] for r in first_two)
 s=state(pg);s['deck'][0].update(title='The Orchard at Midnight',correctTitle='',kind='unknown');install(pg,s)
 ask(pg,3);finish(pg);assert state(pg)['deck'][0]['title']=='The Orchard at Midnight' and 'Yes, that’s the title' in pg.locator('#work-status').inner_text()
 third=pg.evaluate('__questionSounds');assert len(third)==1 and third[0]['ended']
 s=state(pg);s.update(completed=True,stage='summary',index=10,results=[{'index':i,'decision':'APPROVED','correct':True,'penny':1} for i in range(10)]);pg.evaluate('(s)=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',s);pg.reload();pg.wait_for_selector('#summary:not([hidden])');pg.locator('#new-day').click();assert state(pg)['confirmCursor']==3
 s=state(pg);s['stage']='title';s['deck'][0].update(patronId='emma-powell',name='Emma Powell',art=9,title='The House on Briar Lane',correctTitle='',kind='ordinary',card='001427');install(pg,s);ask(pg,4);finish(pg)
 fourth=pg.evaluate('__questionSounds');assert len(fourth)==1 and fourth[0]['ended'] and abs(fourth[0]['duration']-first_two[0]['duration'])<.001
 assert first_two[0]['duration']<third[0]['duration']<first_two[1]['duration']
 s=state(pg);s['deck'][0].update(title='The Hous on Briar Lane',correctTitle='The House on Briar Lane',kind='misspelling');install(pg,s);ask(pg,5);pg.reload();ready(pg)
 assert state(pg)['confirmCursor']==5 and state(pg)['deck'][0]['title']=='The Hous on Briar Lane' and not pg.evaluate('__questionSounds')
 assert not errors,errors;ctx.close();b.close()
report={'allThreeOriginalConfirmationClipsPlayAndEnd':True,'timestampOrderThenWrap':True,'playedDurationsSeconds':[first_two[0]['duration'],first_two[1]['duration'],third[0]['duration'],fourth[0]['duration']],'questionAudioStartsOnPatronClick':True,'typoChangesOnlyAfterQuestionFinishes':True,'genuineUnknownRemainsUnchanged':True,'repeatClicksAndShortcutsCannotInterruptQuestion':True,'cursorPersistsAcrossReloadAndNewDay':True,'reloadDuringQuestionDoesNotReplayOrPrematurelyCorrect':True,'pageErrors':errors}
(root/'review/confirmation-audio.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
