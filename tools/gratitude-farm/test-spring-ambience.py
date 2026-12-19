"""Check farm music and spring ambience: original bytes, looping and scene lifetime."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64,hashlib,json,shutil

repo=Path(__file__).resolve().parents[2]
spec=json.loads((repo/'tools/gratitude-farm/day-sequence/sources.json').read_text())
record=spec['looseAudio']['spring_ambience']
raw=Path('/workspace/gratitude-day-sequence/preview/Gratitude-Farm.html').read_text()
data=json.loads(raw.split('const DATA=',1)[1].split(';</script>',1)[0])
for key in ['spring_ambience','farm_theme']:
    audio=base64.b64decode(data['audio'][key].split(',',1)[1]);r=spec['looseAudio'][key]
    assert len(audio)==r['bytes'] and hashlib.sha256(audio).hexdigest()==r['sha256']
with sync_playwright()as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1000,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.add_init_script("""(()=>{const d=new Date(),date=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');localStorage.setItem('hmGratitudeFarmJournal.v1',JSON.stringify({version:1,entries:[],draft:{id:'ambience-test',date,joys:['A friend.','A warm drink.','A quiet evening.'],done:[true,true,true]},muted:false}));window.ambienceNodes=[];window.ambienceStops=0;window.farmNodes=[];window.farmStops=0;const start=AudioBufferSourceNode.prototype.start,stop=AudioBufferSourceNode.prototype.stop;AudioBufferSourceNode.prototype.start=function(...args){if(window.FarmDay&&this.context===engine?.ctx&&this.buffer===engine?.buffers.spring_ambience)ambienceNodes.push(this);if(window.FarmDay&&this.context===engine?.ctx&&this.buffer===engine?.buffers.farm_theme)farmNodes.push(this);return start.apply(this,args);};AudioBufferSourceNode.prototype.stop=function(...args){if(ambienceNodes.includes(this))ambienceStops++;if(farmNodes.includes(this))farmStops++;return stop.apply(this,args);};})()""")
    page.goto('http://127.0.0.1:3000/',timeout=90000)
    page.wait_for_function('()=>window.FarmDay?.status().ready',timeout=100000)
    assert page.evaluate('ambienceNodes.length===0&&farmNodes.length===0')
    page.evaluate('OutdoorMockup.enterFarm()')
    page.wait_for_function('()=>farmNodes.length===1',timeout=10000)
    theme=page.evaluate('({duration:farmNodes[0].buffer.duration,loop:farmNodes[0].loop,loopStart:farmNodes[0].loopStart,loopEnd:farmNodes[0].loopEnd,rate:farmNodes[0].playbackRate.value,detune:farmNodes[0].detune.value})')
    assert 129<theme['duration']<131 and theme['loop'] and theme['loopStart']==0 and theme['loopEnd']==theme['duration'] and theme['rate']==1 and theme['detune']==0,theme
    page.get_by_role('button',name='Sound on',exact=True).click();assert page.evaluate('engine.gain.gain.value===0&&farmNodes.length===1&&farmStops===0')
    page.get_by_role('button',name='Sound off',exact=True).click();assert page.evaluate('engine.gain.gain.value===.5&&farmNodes.length===1')
    page.get_by_role('button',name='Minimize Gratitude Farm',exact=True).click();page.wait_for_timeout(200)
    assert page.evaluate("engine.ctx.state==='suspended'&&farmNodes.length===1")
    page.get_by_role('button',name='Restore Gratitude Farm',exact=True).click();page.wait_for_timeout(200)
    assert page.evaluate("engine.ctx.state==='running'&&farmNodes.length===1&&farmStops===0")
    page.get_by_role('button',name='Write in diary',exact=True).click()
    page.wait_for_function("()=>FarmDay.status().scene==='spring'",timeout=8000)
    page.wait_for_timeout(200)
    assert page.evaluate('farmStops===1&&ambienceNodes.length===1&&ambienceNodes[0].loop&&ambienceNodes[0].playbackRate.value===1&&ambienceNodes[0].detune.value===0')
    loop=page.evaluate("""async()=>{
        const b=engine.buffers.spring_ambience,rate=b.sampleRate,ctx=new OfflineAudioContext(b.numberOfChannels,Math.ceil(rate*.5),rate),s=ctx.createBufferSource();s.buffer=b;s.loop=true;s.loopStart=0;s.loopEnd=b.duration;s.connect(ctx.destination);s.start(0,b.duration-.2);const rendered=await ctx.startRendering();let error=0,energy=0;for(let ch=0;ch<b.numberOfChannels;ch++){const a=rendered.getChannelData(ch),ref=b.getChannelData(ch);for(let i=Math.round(rate*.22);i<Math.round(rate*.45);i++){const wanted=ref[i-Math.round(rate*.2)];error=Math.max(error,Math.abs(a[i]-wanted));energy+=a[i]*a[i];}}return{duration:b.duration,loopEnd:ambienceNodes[0].loopEnd,maxWrapError:error,energyAfterWrap:energy};
    }""")
    assert abs(loop['duration']-record['durationSeconds'])<.1 and loop['maxWrapError']<.001 and loop['energyAfterWrap']>0,loop
    page.get_by_role('button',name='Sound on',exact=True).click();assert page.evaluate('engine.gain.gain.value===0&&ambienceNodes.length===1')
    page.get_by_role('button',name='Sound off',exact=True).click();assert page.evaluate('engine.gain.gain.value===.5&&ambienceNodes.length===1')
    page.get_by_role('button',name='Minimize Gratitude Farm',exact=True).click();page.wait_for_timeout(200)
    assert page.evaluate("engine.ctx.state==='suspended'&&ambienceNodes.length===1")
    page.get_by_role('button',name='Restore Gratitude Farm',exact=True).click();page.wait_for_timeout(200)
    assert page.evaluate("engine.ctx.state==='running'&&ambienceNodes.length===1&&ambienceStops===0")
    page.wait_for_function("()=>FarmDay.status().stage==='spring'",timeout=10000)
    page.get_by_role('button',name='New entry',exact=True).click()
    assert page.evaluate("FarmDay.status().scene==='farm'&&ambienceStops===1")
    page.wait_for_function('()=>farmNodes.length===2',timeout=10000)
    assert page.evaluate('ambienceNodes.length===1&&farmStops===1')
    page.evaluate("phaseTo('title')")
    assert page.evaluate('farmStops===2&&ambienceStops===1')
    page.wait_for_timeout(300);assert page.evaluate('farmNodes.length===2&&ambienceNodes.length===1')
    page.evaluate('OutdoorMockup.enterFarm()')
    page.wait_for_function('()=>farmNodes.length===3',timeout=10000)
    assert page.evaluate('farmStops===2&&ambienceStops===1')
    assert not errors,errors
    browser.close()
report={'farmTheme':{'sourceSha256':spec['looseAudio']['farm_theme']['sha256'],'originalMp3BytesUnchanged':True,'playback':theme,'startsOnFarmEntry':True,'singleLoopPerVisit':True,'stopsOnSpringAndTitle':True,'muteAndXpPauseResume':True},'sourceSha256':record['sha256'],'originalMp3BytesUnchanged':True,'loop':loop,'singleLoopOnSceneEntry':True,'muteUnmuteWithoutRestart':True,'xpMinimizeResumeWithoutDuplicate':True,'stopsWhenReturningToFarm':True,'noPageErrors':True}
(repo/'tools/gratitude-farm/SPRING-AMBIENCE-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
