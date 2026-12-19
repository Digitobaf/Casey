"""Sound starts on despite old mute settings; ordinary interaction unlocks audio."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
repo=Path(__file__).resolve().parents[2]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox','--autoplay-policy=document-user-activation-required'])
    page=browser.new_page(viewport={'width':1000,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.add_init_script("""(()=>{if(!localStorage.getItem('sound-test-seeded')){const d=new Date(),date=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');localStorage.setItem('hmGratitudeOutdoorMockup.v1',JSON.stringify({joys:['Legacy joy.','',''],muted:true}));localStorage.setItem('hmGratitudeFarmJournal.v1',JSON.stringify({version:1,entries:[],draft:{id:'sound-default-test',date,joys:['A kind message.','A warm drink.',''],done:[true,false,false]},muted:true,bgmVolume:.4}));localStorage.setItem('sound-test-seeded','yes');}})()""")
    page.goto('http://127.0.0.1:3000/',timeout=90000);page.wait_for_function('()=>window.FarmDay?.status().ready',timeout=100000)
    assert page.get_by_role('button',name='Sound on',exact=True).get_attribute('aria-pressed')=='false'
    assert page.evaluate('!OutdoorMockup.status().muted&&engine.gain.gain.value===.5&&FarmDay.status().bgmVolume===.4')
    page.evaluate('OutdoorMockup.enterFarm()');page.wait_for_function('()=>engine.buffers.farm_theme',timeout=10000)
    # Exercise recovery from a real suspended context, as after a browser audio block.
    page.evaluate('engine.ctx.suspend()')
    initial=page.evaluate('engine.ctx.state')
    assert initial=='suspended',initial
    # No sound-button interaction: the normal title-bar click unlocks the audio graph.
    page.locator('.farm-titlebar').click(position={'x':200,'y':14});page.wait_for_function("()=>engine.ctx.state==='running'",timeout=5000)
    page.evaluate('window.soundProbe=engine.ctx.createAnalyser();soundProbe.fftSize=2048;engine.gain.connect(soundProbe)')
    page.wait_for_timeout(400)
    peak=page.evaluate('()=>{const samples=new Float32Array(soundProbe.fftSize);soundProbe.getFloatTimeDomainData(samples);return Math.max(...samples.map(Math.abs));}')
    assert peak>.0001,peak
    page.get_by_role('button',name='Sound on',exact=True).click();page.locator('.farm-titlebar').click(position={'x':200,'y':14})
    assert page.evaluate('OutdoorMockup.status().muted&&engine.gain.gain.value===0')
    assert page.evaluate("JSON.parse(localStorage.getItem('hmGratitudeFarmJournal.v1')).muted") is True
    page.reload(timeout=90000);page.wait_for_function('()=>window.FarmDay?.status().ready',timeout=100000)
    assert page.get_by_role('button',name='Sound on',exact=True).get_attribute('aria-pressed')=='false'
    assert page.evaluate('!OutdoorMockup.status().muted&&FarmDay.status().bgmVolume===.4')
    assert page.evaluate('FarmDay.status().joys')==['A kind message.','A warm drink.','']
    assert page.evaluate('FarmDay.status().done')==[True,False,False]
    assert not errors,errors
    browser.close()
report={'defaultsOnWithPreviouslyMutedLegacyAndJournal':True,'suspendedContextResumed':initial,'ordinaryClickUnlocksWithoutSoundToggle':True,'measuredAudioPeak':peak,'manualMuteHonoredForSession':True,'reloadStartsOn':True,'bgmLevelAndJoysPreserved':True,'noPageErrors':True}
(repo/'tools/gratitude-farm/SOUND-DEFAULT-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
