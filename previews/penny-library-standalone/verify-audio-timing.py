"""Check cold-load bell/renewal timing, repeat clicks, muting and name completion."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil,time
root=Path(__file__).resolve().parent
instrument='''window.__soundStarts=[];window.__soundTriggers=[];window.__resumes=[];
const originalResume=AudioContext.prototype.resume;AudioContext.prototype.resume=function(...a){const context=this;return originalResume.apply(this,a).then(v=>{__resumes.push({state:context.state,at:performance.now()});return v;});};
document.addEventListener('click',e=>{if(e.target.closest('#bell'))__soundTriggers.push({kind:'bell',at:performance.now()});if(e.target.closest('#stamp'))__soundTriggers.push({kind:'stamp',at:performance.now()});},true);
document.addEventListener('submit',e=>{if(e.target.id==='decision-form'&&document.querySelector('#decision-input').value==='RENEW')__soundTriggers.push({kind:'renew',at:performance.now()});},true);
const original=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){const duration=this.buffer?.duration,kind=duration>.9&&duration<1.1?'bell':duration>2?'renew':duration>.4&&duration<.9?'stamp':'key',trigger=__soundTriggers.filter(t=>t.kind===kind).at(-1);__soundStarts.push({kind,delay:trigger?performance.now()-trigger.at:null,duration,contextState:this.context.state,offset:a[1]||0});return original.apply(this,a);};'''
requests=[];errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':900,'height':1100},reduced_motion='reduce');ctx.add_init_script(instrument);pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)))
 def delay_sound(route):
  requests.append(route.request.url);time.sleep(.15);route.continue_()
 pg.route('**/assets/sounds/**',delay_sound)
 pg.goto('http://127.0.0.1:3000/The-Penny-Library.html?v=3');pg.wait_for_selector('.library[data-ready="true"]')
 assert len(requests)==6+pg.evaluate("PENNY_LIBRARY_CONFIG.sounds.notInCatalog.length+PENNY_LIBRARY_CONFIG.sounds.checkedOut.length+PENNY_LIBRARY_CONFIG.sounds.confirm.length+PENNY_LIBRARY_CONFIG.sounds.afterStamp.length+2+PENNY_LIBRARY_CONFIG.sounds.closing.variants.length")
 pg.locator('#bell').click();pg.locator('#bell').click();pg.locator('#bell').click();pg.wait_for_timeout(50)
 starts=pg.evaluate('__soundStarts.filter(s=>s.kind==="bell")');assert len(starts)==3 and all(0<=s['delay']<25 for s in starts),starts
 assert all(s['contextState']=='running' for s in starts),starts
 assert len(requests)==6+pg.evaluate("PENNY_LIBRARY_CONFIG.sounds.notInCatalog.length+PENNY_LIBRARY_CONFIG.sounds.checkedOut.length+PENNY_LIBRARY_CONFIG.sounds.confirm.length+PENNY_LIBRARY_CONFIG.sounds.afterStamp.length+2+PENNY_LIBRARY_CONFIG.sounds.closing.variants.length")
 pg.locator('#sound').click();pg.locator('#bell').click();assert len(pg.evaluate('__soundStarts'))==3
 pg.locator('#sound').click();pg.locator('#bell').click();assert len(pg.evaluate('__soundStarts'))==4
 # An expired fixture: the sound starts on RENEW, before any name has been entered.
 saved=pg.evaluate('PennyLibrary.getState()');saved['deck'][0].update(title='The House on Briar Lane',card='004892');pg.evaluate('(s)=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',saved);pg.reload();pg.wait_for_selector('.library[data-ready="true"]')
 patron=pg.evaluate('PennyLibrary.getState().deck[0]')
 pg.locator('#title-input').fill(patron['title']);pg.locator('#title-input').press('Enter');pg.locator('#card-input').fill(patron['card']);pg.locator('#card-input').press('Enter')
 pg.locator('#decision-input').fill('RENEW');pg.locator('#decision-input').press('Enter')
 renew=pg.evaluate('__soundStarts.filter(s=>s.kind==="renew")');assert len(renew)==1 and 0<=renew[0]['delay']<25,renew
 assert pg.evaluate('PennyLibrary.lookupCard("004892")')=='EXPIRED' and pg.locator('#renew-name-input').is_enabled()
 pg.locator('#renew-name-input').fill(patron['name']);pg.locator('#renew-name-input').press('Enter')
 assert pg.evaluate('PennyLibrary.lookupCard("004892")')=='VALID' and len(pg.evaluate('__soundStarts.filter(s=>s.kind==="renew")'))==1
 pg.locator('#decision-input').fill('APPROVED');pg.locator('#stamp').click()
 stamp=pg.evaluate('__soundStarts.filter(s=>s.kind==="stamp")');assert len(stamp)==1 and 0<=stamp[0]['delay']<25 and stamp[0]['offset']==.055,stamp
 assert pg.locator('#slip-canvas').get_attribute('data-stamped')=='APPROVED'
 assert not errors,errors
 ctx.close();b.close()
report={'bellDecodedBeforeFirstClickOnColdLoad':True,'firstAndRepeatedBellStartDelaysMs':[s['delay'] for s in starts],'noAudioFetchDuringClick':True,'mutingAndUnmutingPreserved':True,'renewalStartsOnRENEWBeforeName':True,'renewalStartDelayMs':renew[0]['delay'],'fullNameCommitsCardWithoutSecondSound':True,'stampSoundAndInkMatchClick':True,'stampStartDelayMs':stamp[0]['delay'],'stampQuietLeadInSkippedWithoutChangingFile':True,'pageErrors':errors}
(root/'review/audio-timing.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
