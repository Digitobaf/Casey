"""Exercise the actual crate hit targets and optional dog care without logging a joy."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil,hashlib,base64
repo=Path(__file__).resolve().parents[2]
spec=json.loads((repo/'tools/gratitude-farm/day-sequence/sources.json').read_text())
raw=Path('/workspace/gratitude-day-sequence/preview/Gratitude-Farm.html').read_text();data=json.loads(raw.split('const DATA=',1)[1].split(';</script>',1)[0])
original=Path('/workspace/gratitude-outdoor-mockup/Gratitude-Farm-Outdoor-Mockup.html').read_text();original=json.loads(original.split('const DATA=',1)[1].split(';</script>',1)[0])
assert 'dogPickupVideo' not in data and 'dogCare' not in data['calmAnimals']
for f in [original['idleDown'],original['idleUp'],*original['walk']['up'],*original['walk']['down']]:assert data['images'][f['key']]==original['images'][f['key']]
for key,r in spec['calmAnimals']['frames'].items():
    if key.startswith('calm_dog_'):assert hashlib.sha256(base64.b64decode(data['images'][key].split(',',1)[1])).hexdigest()==r['sha256']
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1000,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.add_init_script("""(()=>{if(!localStorage.getItem('hmGratitudeFarmJournal.v1')){const d=new Date(),date=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');localStorage.setItem('hmGratitudeFarmJournal.v1',JSON.stringify({version:1,entries:[],draft:{id:'dog-care-test',date,joys:['A kind message.','A warm drink.',''],done:[true,false,false]},muted:false}));}const connect=AudioNode.prototype.connect;window.musicNodes=[];AudioNode.prototype.connect=function(target,...args){if(this instanceof AudioBufferSourceNode&&window.FarmDay&&this.buffer===engine?.buffers.farm_theme){window.musicGain=target;musicNodes.push(this);}return connect.call(this,target,...args);};})()""")
    page.goto('http://127.0.0.1:3000/',timeout=90000);page.wait_for_function('()=>window.FarmDay?.status().ready',timeout=100000)
    assert page.evaluate("!DATA.animalMotion.dogFrames&&!Object.keys(IM).some(k=>k.startsWith('day_dog_pickup_'))")
    assert page.locator('.farm-volume-crate:visible').count()==0
    page.evaluate('OutdoorMockup.enterFarm()');page.wait_for_function('()=>window.musicGain',timeout=10000)
    stage=page.evaluate('FarmDay.status().stage');lower=page.get_by_role('button',name='Decrease music volume',exact=False);higher=page.get_by_role('button',name='Increase music volume',exact=False)
    lower.click();page.wait_for_timeout(200)
    assert page.evaluate('FarmDay.status().bgmVolume===.9&&Math.abs(musicGain.gain.value-.9)<.01&&engine.gain.gain.value===.5&&musicNodes.length===1')
    assert page.evaluate('FarmDay.status().stage')==stage
    for i in range(12):lower.click()
    page.wait_for_timeout(200);assert page.evaluate('FarmDay.status().bgmVolume===0&&musicGain.gain.value<.001&&engine.gain.gain.value===.5')
    for i in range(12):higher.click()
    page.wait_for_timeout(200);assert page.evaluate('FarmDay.status().bgmVolume===1&&musicGain.gain.value>.999&&musicNodes.length===1')
    for i in range(4):lower.click()
    assert page.evaluate("JSON.parse(localStorage.getItem('hmGratitudeFarmJournal.v1')).bgmVolume") == .6
    # The same targets track the drawn crates in a maximized, differently scaled viewport.
    page.get_by_role('button',name='Maximize Gratitude Farm',exact=True).click();higher.click();lower.focus();page.keyboard.press('Enter')
    assert page.evaluate('FarmDay.status().bgmVolume')==.6
    b=page.locator('#screen').bounding_box();page.screenshot(path='/workspace/gratitude-day-sequence/review/volume-crates.png',clip={'x':b['x']+298*b['width']/384,'y':b['y']+73*b['height']/288,'width':48*b['width']/384,'height':40*b['height']/288})
    page.get_by_role('button',name='Restore Gratitude Farm',exact=True).click()
    page.evaluate("if(FarmDay.status().stage==='watering')document.querySelector('#start').click()")
    page.wait_for_function("()=>FarmDay.status().stage==='joy'")
    before=page.evaluate('({joys:FarmDay.status().joys,done:FarmDay.status().done,index:FarmDay.status().joyIndex,entries:FarmDay.status().entries,input:document.querySelector("#joy").value})')
    def click_dog():
        d=page.evaluate("FarmActors.status().animals.find(a=>a.id==='dog')");b=page.locator('#screen').bounding_box();page.mouse.click(b['x']+d['x']*b['width']/384,b['y']+(d['y']-10)*b['height']/288)
    click_dog();page.wait_for_function("()=>FarmDay.status().stage==='dogLoved'",timeout=15000)
    assert page.evaluate("FarmActors.status().animals.find(a=>a.id==='dog').pose.startsWith('calm_dog_')&&!care")
    assert page.evaluate("reaction?.animal.id==='dog'&&!animals.find(a=>a.id==='dog').carried&&FarmGround.clear(animals.find(a=>a.id==='dog').x,animals.find(a=>a.id==='dog').y,...FarmGround.footprint.dog)")
    page.locator('#screen').screenshot(path='/workspace/gratitude-day-sequence/review/dog-loved-crates.png')
    page.wait_for_function("()=>FarmDay.status().stage==='joy'",timeout=4000)
    after=page.evaluate('({joys:FarmDay.status().joys,done:FarmDay.status().done,index:FarmDay.status().joyIndex,entries:FarmDay.status().entries,input:document.querySelector("#joy").value})')
    assert after==before,(before,after)
    # Repeating the greeting stays on the original sprites and does not carry the dog.
    click_dog();page.wait_for_function("()=>FarmDay.status().stage==='dogLoved'",timeout=15000)
    assert page.evaluate("!animals.find(a=>a.id==='dog').carried&&FarmActors.status().animals.find(a=>a.id==='dog').pose.startsWith('calm_dog_')")
    page.keyboard.press('ArrowLeft');page.wait_for_timeout(100)
    assert page.evaluate("FarmDay.status().stage==='joy'")
    assert page.evaluate('FarmDay.status().done')==before['done']
    page.reload(timeout=90000);page.wait_for_function('()=>window.FarmDay?.status().ready',timeout=100000)
    assert page.evaluate('FarmDay.status().bgmVolume')==.6
    assert not errors,errors
    browser.close()
report={'cratesChangeOnlyBgm':True,'stepsPercent':10,'clampedAtZeroAndOneHundred':True,'oneMusicSourceWhileAdjusting':True,'scaledWindowAndKeyboardTargets':True,'volumeRestoredAfterReload':True,'dogPickupRemoved':True,'originalPeteWalkingAndIdleSpritesUnchanged':True,'originalCalmDogSpriteHashesUnchanged':True,'heartOnlyDogVisitWithoutCarrying':True,'joysProgressAndTextUnchanged':True,'noPageErrors':True}
(repo/'tools/gratitude-farm/CRATES-DOG-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
