"""Check occasional, non-repeating approval reactions and real audio timing."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil,subprocess
root=Path(__file__).resolve().parent
files={p.stat().st_size:p.name for p in (root/'assets/sounds/after-stamp').glob('*.mp3')};files[(root/'assets/sounds/deeper.mp3').stat().st_size]='stamp'
instrument=r'''window.__clips=[];window.__fast=false;const names=FILES,decoded=new WeakMap(),decode=BaseAudioContext.prototype.decodeAudioData;BaseAudioContext.prototype.decodeAudioData=function(bytes,...args){const name=names[bytes.byteLength];return decode.call(this,bytes,...args).then(b=>{if(name)decoded.set(b,name);return b;});};const start=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...args){const name=decoded.get(this.buffer);if(name){const row={name,at:performance.now(),end:null};__clips.push(row);this.addEventListener('ended',()=>row.end=performance.now(),{once:true});if(name!=='stamp'&&__fast)return start.call(this,0,0,.025);}return start.apply(this,args);};'''.replace('FILES',json.dumps(files))
errors=[];chosen=[]
def ready(pg):pg.wait_for_selector('.library[data-ready="true"]')
def state(pg):return pg.evaluate('PennyLibrary.getState()')
def fixture(pg,probability=1,sound=True):
 s=state(pg);s.update(index=0,results=[],stage='waiting',completed=False,sound=sound,dailyRenewal={'done':True,'card':'','requestIndex':-1},checks={'title':False,'card':False},draft={'title':'','card':'','decision':'','renewName':''});s['deck'][0].update(title='The House on Briar Lane',correctTitle='',kind='ordinary',card='001427');pg.evaluate('(s)=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',s);pg.reload();ready(pg);pg.evaluate('(p)=>{PENNY_LIBRARY_CONFIG.afterStampProbability=p;window.__fast=true}',probability);pg.keyboard.press('Backslash');pg.wait_for_function('()=>document.querySelector("#slip-popup").open');pg.locator('#title-input').fill('The House on Briar Lane');pg.locator('#title-input').press('Enter');pg.locator('#card-input').fill('001427');pg.locator('#card-input').press('Enter');pg.locator('#decision-input').fill('APPROVED')
def stamp(pg):pg.keyboard.press('ShiftRight');pg.wait_for_function('()=>PennyLibrary.getState().stage==="waiting"');return pg.evaluate('__clips')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':900,'height':1100},reduced_motion='reduce');ctx.add_init_script(instrument);pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto('http://127.0.0.1:3000/The-Penny-Library.html?v=13');ready(pg);assert pg.evaluate('PENNY_LIBRARY_CONFIG.afterStampProbability')==.35
 # One real full recording, then shortened audio for repeated selection checks.
 fixture(pg);pg.evaluate('__fast=false');rows=stamp(pg);assert len(rows)==2 and rows[0]['name']=='stamp' and rows[1]['end'] and rows[1]['at']>=rows[0]['end']-5;chosen.append(rows[1]['name'])
 for i in range(7):
  previous=state(pg)['lastAfterStampFile'];fixture(pg);rows=stamp(pg);assert len(rows)==2 and rows[1]['name']!=Path(previous).name;chosen.append(rows[1]['name']);assert Path(state(pg)['lastAfterStampFile']).name==rows[1]['name']
 # Carry the exclusion across a real new-day button click.
 s=state(pg);last=s['lastAfterStampFile'];s.update(completed=True,stage='summary',index=len(s['deck']),results=[{'index':i,'decision':'APPROVED','correct':True,'penny':1} for i in range(len(s['deck']))]);pg.evaluate('(s)=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',s);pg.reload();ready(pg);pg.locator('#new-day').click();assert state(pg)['lastAfterStampFile']==last
 fixture(pg,0);rows=stamp(pg);assert [r['name'] for r in rows]==['stamp'] and state(pg)['lastAfterStampFile']==last
 fixture(pg,1,False);assert not stamp(pg) and state(pg)['lastAfterStampFile']==last
 fixture(pg);pg.locator('#decision-input').fill('DENIED');pg.locator('#decision-input').press('Enter');pg.wait_for_function('()=>PennyLibrary.getState().stage==="waiting"');assert not pg.evaluate('__clips') and state(pg)['lastAfterStampFile']==last
 # Reload during a real reaction retains its fee/last clip, without replaying audio.
 fixture(pg);pg.evaluate('__fast=false');pg.keyboard.press('ShiftRight');pg.wait_for_function('()=>__clips.length===2');s=state(pg);assert s['results'][0]['afterStampFile']==s['lastAfterStampFile'];pg.reload();ready(pg);assert not pg.evaluate('__clips') and len(state(pg)['results'])==1 and state(pg)['lastAfterStampFile']==s['lastAfterStampFile'] and state(pg)['stage']=='waiting'
 assert not errors,errors;ctx.close();b.close()
# Exercise the actual selector's default probability over many random draws.
source=(root/'assets/game.js').read_text();selector=source[source.index('function chooseAfterStamp()'):source.index('async function serve(choice)')]
script="const C={sounds:{afterStamp:Array.from({length:10},(_,i)=>String(i))},afterStampProbability:.35},state={sound:true,lastAfterStampFile:''},pick=(a,r)=>a[Math.floor(r()*a.length)];"+selector+"let count=0;for(let i=0;i<10000;i++){const next=chooseAfterStamp();if(next){if(next===state.lastAfterStampFile)throw Error('repeat');state.lastAfterStampFile=next;count++}}if(count<3000||count>4000)throw Error('frequency '+count);console.log(count)"
count=int(subprocess.check_output(['node','-e',script],text=True))
report={'clips':10,'probability':.35,'selectedIn10000Draws':count,'fullReactionStartsAfterStampSound':True,'randomBrowserSelections':chosen,'neverRepeatsAcrossReloadsAndNewDays':True,'mutedSkippedAndDeniedLoansDoNotSelect':True,'reloadDuringReactionDoesNotReplayOrDuplicateFee':True,'pageErrors':errors}
(root/'review/after-stamp.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
