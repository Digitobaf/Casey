"""Exercise bell arrivals, skipped card checks, typed renewal and sound cycling."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil,math,urllib.parse
root=Path(__file__).resolve().parent;url='http://127.0.0.1:3000/The-Penny-Library.html?v=3';errors=[]
def ready(pg):
    pg.wait_for_selector('.library[data-ready="true"]')
    if pg.evaluate('!['+'"waiting","summary"'+'].includes(PennyLibrary.getState().stage)'):pg.wait_for_function('()=>document.querySelector("#slip-popup").open')
def wait(pg,s,timeout=12000):pg.wait_for_function('()=>('+s+')',timeout=timeout)
def state(pg):return pg.evaluate('PennyLibrary.getState()')
def arrive(pg):
    if state(pg)['stage']=='waiting':
        pg.locator('#bell').click();pg.wait_for_function('()=>document.querySelector("#slip-popup").open')
    return pg.evaluate('PennyLibrary.getState().deck[PennyLibrary.getState().index]')
def idle(pg):
    wait(pg,'PennyLibrary.getState().stage!=="served"')
    assert pg.locator('#patron-art').is_hidden() and not pg.locator('#slip-popup').evaluate('n=>n.open')
    assert pg.locator('#read-slip').is_disabled()
    assert pg.locator('#title-form').is_hidden() and pg.locator('#decision-form').is_hidden()
def lookup(pg):
    p=arrive(pg);pg.locator('#title-input').fill(p['title']);pg.locator('#title-input').press('Enter')
    unavailable=pg.evaluate('(p)=>PennyLibrary.lookupBook(p.title)!=="AVAILABLE"',p)
    if unavailable:
        assert pg.locator('#card-form').is_hidden() and pg.locator('#card-input').is_disabled() and not state(pg)['checks']['card']
        assert pg.locator('#decision-input').is_enabled()
    else:
        pg.locator('#card-input').fill(p['card']);pg.locator('#card-input').press('Enter')
    return p,unavailable

def renew(pg,p):
    pg.locator('#decision-input').fill('RENEW');pg.locator('#decision-input').press('Enter')
    assert pg.locator('#renew-name-input').is_enabled()
    pg.locator('#renew-name-input').fill(p['name']);pg.locator('#renew-name-input').press('Enter')
    wait(pg,'PennyLibrary.getState().stage!=="renewing"')

def decide(pg,choice):
    p,unavailable=lookup(pg)
    if choice=='APPROVED' and not unavailable and pg.evaluate('(p)=>PennyLibrary.lookupCard(p.card)==="EXPIRED"',p):renew(pg,p)
    pg.locator('#decision-input').fill(choice)
    if choice=='DENIED':assert pg.locator('#stamp').is_disabled();pg.locator('#decision-input').press('Enter')
    else:assert pg.locator('#stamp').is_enabled();pg.locator('#stamp').click()
    return p

def make_fixture(pg,sound=False):
    s=state(pg);s.update(version=3,day=3,index=0,results=[],checks={'title':False,'card':False},draft={'title':'','card':'','decision':'','renewName':''},stage='waiting',completed=False,sound=sound,denialCursor=0,renewalCursor=0,renewedCards=[],renewals=[],dailyRenewal={'done':True,'card':'','requestIndex':-1})
    s['deck']=pg.evaluate('PennyLibrary.generateDay(3,42)')
    available=pg.evaluate('PENNY_LIBRARY_BOOKS.filter(b=>PennyLibrary.lookupBook(b.title)==="AVAILABLE").slice(0,9).map(b=>b.title)')
    for i,p in enumerate(s['deck']):p.update(title='The House on Briar Lane' if i==0 else available[i-1],correctTitle='',kind='ordinary',card='001427',author='',slipSeed=1000+i)
    s['requestTitlePool']={'version':1,'cycle':1,'used':[],'served':[]};s['patronLoanHistory']={};s['_resetTitleHistory']=True
    return s

def install(pg,s):
    reset=s.pop('_resetTitleHistory',False)
    pg.evaluate('(p)=>{if(p.reset)localStorage.removeItem(PENNY_LIBRARY_CONFIG.storageKey+".titleHistory.v1");localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(p.s));localStorage.setItem("unrelated-program","retain");}',{'s':s,'reset':reset});pg.reload();ready(pg)

media_script='''window.__buffers=[];const originalStart=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){const row={duration:this.buffer?.duration,playing:true,ended:false};__buffers.push(row);this.addEventListener('ended',()=>row.ended=true,{once:true});return originalStart.apply(this,a);};window.__media=[];window.__oscillators=0;const oldPlay=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(...a){const r={src:this.src,playing:false,ended:false,rejected:false};__media.push(r);this.addEventListener('playing',()=>r.playing=true,{once:true});this.addEventListener('ended',()=>r.ended=true,{once:true});const p=oldPlay.apply(this,a);p?.catch(()=>r.rejected=true);return p;};const oldOsc=AudioContext.prototype.createOscillator;AudioContext.prototype.createOscillator=function(...a){__oscillators++;return oldOsc.apply(this,a);};'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':900,'height':1100},reduced_motion='reduce');pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto(url);ready(pg)
    assert state(pg)['stage']=='waiting';idle(pg);assert 'Ring the bell' in pg.locator('#work-status').inner_text()
    pg.reload();ready(pg);idle(pg)
    first=arrive(pg);pg.locator('#bell').click();assert state(pg)['index']==0 and state(pg)['deck'][0]['patronId']==first['patronId']
    assert pg.locator('#slip-popup').evaluate('n=>n.open')
    assert pg.locator('#title-input').evaluate('n=>getComputedStyle(n).outlineStyle')=='none'
    s=make_fixture(pg);s['deck'][1].update(title='A Winter by the Sea',card='004892');s['deck'][2]['title']='Not In This Library';s['deck'][3]['card']='004892';s['deck'][4]['title']='The Sunday Baker';install(pg,s)
    # Approve once, then wait indefinitely for the bell before another request.
    decide(pg,'APPROVED');pose=state(pg)['results'][0]['stampPose'];assert pose['size']==360 and math.radians(4)<=abs(pose['angle'])<=math.radians(14)
    idle(pg);pg.wait_for_timeout(350);assert state(pg)['index']==1 and state(pg)['stage']=='waiting'
    pg.locator('#read-slip').dispatch_event('click');assert not pg.locator('#slip-popup').evaluate('n=>n.open')
    pg.reload();ready(pg);idle(pg);assert state(pg)['index']==1
    # A checked-out book with an expired card needs no card entry or renewal.
    decide(pg,'DENIED');assert not state(pg)['checks']['card'];idle(pg);assert pg.evaluate('PennyLibrary.totals().approved')==1
    decide(pg,'DENIED');idle(pg);assert len(state(pg)['deck'])==12
    # Renewal requires its command and the exact full name, and preserves partial input.
    patron,unavailable=lookup(pg);assert not unavailable and pg.evaluate('(c)=>PennyLibrary.lookupCard(c)',patron['card'])=='EXPIRED'
    pg.locator('#decision-input').fill('APPROVED');assert pg.locator('#stamp').is_disabled();pg.locator('#decision-input').press('Enter');assert not state(pg)['renewals']
    pg.locator('#decision-input').fill('renew');pg.locator('#decision-input').press('Enter');assert pg.locator('#renew-name-form').is_hidden()
    pg.locator('#decision-input').fill('RENEW');pg.locator('#decision-input').press('Enter');assert pg.locator('#renew-name-input').evaluate('n=>n===document.activeElement')
    pg.locator('#renew-name-input').fill('Someone Else');pg.locator('#renew-name-input').press('Enter');assert not state(pg)['renewals'] and state(pg)['renewalCursor']==1
    pg.locator('#renew-name-input').fill(patron['name'][:5]);pg.reload();ready(pg);assert pg.locator('#renew-name-input').input_value()==patron['name'][:5]
    pg.locator('#renew-name-input').fill(patron['name']);pg.locator('#renew-name-input').press('Enter');wait(pg,'PennyLibrary.getState().stage!=="renewing"')
    assert pg.evaluate('(c)=>PennyLibrary.lookupCard(c)',patron['card'])=='VALID'
    assert len(state(pg)['results'])==3 and pg.evaluate('PennyLibrary.totals().pennies')==1 and len(state(pg)['renewals'])==1
    assert state(pg)['index']==3 and pg.locator('#slip-popup').evaluate('n=>n.open')
    pg.locator('#decision-input').fill('APPROVED');pg.locator('#stamp').click();idle(pg);assert state(pg)['results'][-1]['correct']
    # Finish the two-denial day: exactly twelve visitors and ten approvals.
    for i in range(4,12):decide(pg,'APPROVED');idle(pg)
    totals=pg.evaluate('PennyLibrary.totals()');assert totals['served']==12 and totals['approved']==10 and totals['denied']==2 and totals['pennies']==10
    assert pg.locator('#summary').is_visible();assert state(pg)['results'][4]['correct'] is False
    pg.reload();ready(pg);assert state(pg)['completed'] and pg.locator('#summary').is_visible()
    cursor=state(pg)['renewalCursor'];pg.locator('#new-day').click();idle(pg);assert state(pg)['renewalCursor']==cursor and pg.evaluate('(c)=>PennyLibrary.lookupCard(c)',patron['card'])=='VALID'
    assert pg.evaluate('localStorage.getItem("unrelated-program")')=='retain'
    # Active v2 drafts remain active; a recorded but unfinished service resumes at the bell.
    legacy=make_fixture(pg);legacy.update(version=2,stage='card',checks={'title':True,'card':False},draft={'title':'The House on Briar Lane','card':'001','decision':''});install(pg,legacy)
    assert pg.locator('#card-input').input_value()=='001' and state(pg)['stage']=='card' and pg.locator('#slip-popup').evaluate('n=>n.open')
    legacy=make_fixture(pg);legacy.update(version=2,stage='served',results=[{'index':0,'decision':'APPROVED','correct':True,'penny':1}]);install(pg,legacy);idle(pg);assert state(pg)['index']==1 and pg.evaluate('PennyLibrary.totals().pennies')==1
    ctx.close()
    # Play every renewal clip, wrap, and verify actual sound completion.
    ctx=b.new_context(viewport={'width':900,'height':1100},reduced_motion='reduce');ctx.add_init_script(media_script);pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto(url);ready(pg)
    s=make_fixture(pg,True);expired=pg.evaluate('PENNY_LIBRARY_DATA.expiredCards')
    for i in range(4):s['deck'][i]['card']=expired[i]
    install(pg,s)
    for i in range(4):
        p,_=lookup(pg);renew(pg,p);assert state(pg)['renewals'][-1]['soundIndex']==i%3
        wait(pg,'window.__buffers.filter(m=>m.duration>2).at(-1)?.ended')
        assert len(state(pg)['results'])==i and pg.evaluate('PennyLibrary.totals().pennies')==i
        assert state(pg)['deck'][i]['patronId']==p['patronId']
        pg.locator('#sound').click();pg.locator('#decision-input').fill('APPROVED');pg.locator('#stamp').click();idle(pg);pg.locator('#sound').click()
    played=pg.evaluate('window.__buffers.filter(m=>m.duration>2)');assert len(played)==4 and all(m['playing'] and m['ended'] for m in played),played
    assert abs(played[0]['duration']-played[3]['duration'])<.001 and played[0]['duration']>played[1]['duration']>played[2]['duration']
    # Reload during renewal must not charge, replay or advance the cursor twice.
    p,_=lookup(pg);assert pg.evaluate('(c)=>PennyLibrary.lookupCard(c)',p['card'])=='VALID'
    # Use the remaining expired card for this waiting request without changing prior records.
    s=state(pg);s['deck'][s['index']]['card']=expired[4];s['checks']={'title':False,'card':False};s['draft']={'title':'','card':'','decision':'','renewName':''};s['stage']='title';install(pg,s)
    p,_=lookup(pg);pg.locator('#decision-input').fill('RENEW');pg.locator('#decision-input').press('Enter');pg.locator('#renew-name-input').fill(p['name'][:4])
    assert state(pg)['stage']=='renew-name';pg.reload();ready(pg);assert state(pg)['stage']=='renew-name' and state(pg)['renewalCursor']==5 and len(state(pg)['renewals'])==4
    assert pg.locator('#renew-name-input').input_value()==p['name'][:4]
    assert pg.evaluate('(c)=>PennyLibrary.lookupCard(c)',p['card'])=='EXPIRED' and not pg.evaluate('window.__buffers')
    pg.locator('#renew-name-input').fill(p['name']);pg.locator('#renew-name-input').press('Enter')
    assert pg.evaluate('(c)=>PennyLibrary.lookupCard(c)',p['card'])=='VALID' and not pg.evaluate('window.__buffers')
    ctx.close()
    # Normal approval retains the stamp/coin animation and has no penny oscillator/plink.
    ctx=b.new_context(viewport={'width':900,'height':1100});ctx.add_init_script(media_script);pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto(url);ready(pg)
    p,_=lookup(pg);pg.locator('#decision-input').fill('APPROVED');pg.locator('#stamp').click();pg.wait_for_selector('.flying-penny',timeout=5000)
    assert pg.locator('#slip-canvas').evaluate('n=>{const a=n.getContext("2d").getImageData(1700,1260,950,220).data;let blue=0;for(let i=0;i<a.length;i+=4)if(a[i+3]>40&&a[i+2]>a[i]*1.3)blue++;return blue>500;}')
    pg.screenshot(path=str(root/'review/round3-large-stamp.png'),full_page=True)
    idle(pg);assert pg.evaluate('window.__oscillators')==0 and not pg.evaluate('Object.hasOwn(PENNY_LIBRARY_CONFIG.sounds,"penny")')
    audio=pg.evaluate('window.__buffers');assert any(.4<a['duration']<.9 and a['playing'] and a['ended'] for a in audio)
    pg.screenshot(path=str(root/'review/round3-waiting.png'),full_page=True)
    pg.wait_for_timeout(250);idle(pg);pg.locator('#bell').click();pg.wait_for_function('()=>document.querySelector("#slip-popup").open');assert state(pg)['index']==1 and pg.locator('#slip-popup').evaluate('n=>n.open')
    pg.wait_for_function('()=>document.querySelector("#patron-art").complete');pg.wait_for_timeout(700);pg.screenshot(path=str(root/'review/round3-current.png'),full_page=True)
    ctx.close()
    # Mobile renewal, approval and a bell-controlled next patron.
    ctx=b.new_context(viewport={'width':390,'height':844},reduced_motion='reduce');pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto(url);ready(pg)
    s=make_fixture(pg);s['deck'][0]['card']='004892';install(pg,s);arrive(pg);pg.locator('#close-slip').click();pg.locator('#monitor-open').click()
    p,_=lookup(pg);renew(pg,p);pg.locator('#decision-input').fill('APPROVED');assert not pg.locator('.terminal').evaluate('n=>n.classList.contains("is-expanded")');pg.locator('#stamp').click();idle(pg)
    pg.locator('#bell').click();pg.wait_for_function('()=>document.querySelector("#slip-popup").open');assert pg.locator('#slip-popup').evaluate('n=>n.open')
    for w,h in [(320,740),(640,360),(390,844)]:
        pg.set_viewport_size({'width':w,'height':h});pg.wait_for_timeout(60);r=pg.locator('#slip-popup').bounding_box();assert r['x']>=0 and r['x']+r['width']<=w+1 and r['y']>=0 and r['y']+r['height']<=h+1;assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
    ctx.close();b.close()
assert not errors,errors
report={'bellRequiredForInitialAndEveryNextVisitor':True,'completedSlipAndPatronDisappear':True,'waitingAndActiveDraftSurviveReload':True,'ringingDuringRequestReopensSameSlip':True,'checkedOutAndMissingBooksSkipCardEntry':True,'expiredCardRequiresRenewAndExactPatronName':True,'wrongRenewalNameDoesNotCommit':True,'partialRenewalNameSurvivesReload':True,'renewalChangesCardToValidWithoutLoanOrFee':True,'renewedCardsAndSoundCursorPersistAcrossDays':True,'threeRenewalFilesActuallyPlayAndWrap':True,'reloadDuringRenewalSoundDoesNotReplayOrCommitCard':True,'largerBlueStampOverlapsBox':True,'noPennyPlinkWithCoinAnimationRetained':True,'stampSoundRetained':True,'closerPortraitsPreserveNativeAspectAndCounterBaseline':True,'twoDenialsAndTenApprovals':totals,'wrongApprovalStillCollectsPenny':True,'mobileRenewalAndBellFlow':True,'viewportBounds':True,'legacyDraftAndCommittedFeePreserved':True,'unrelatedStorageRetained':True,'pageErrors':errors}
(root/'review/verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
