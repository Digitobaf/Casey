"""Review the complete supplied watering cycle, source bytes and synchronized WAV."""
from pathlib import Path
import base64, hashlib, json, shutil, time
from PIL import Image
from playwright.sync_api import sync_playwright

repo = Path(__file__).resolve().parents[2]
spec = json.loads((repo/'tools/gratitude-farm/day-sequence/sources.json').read_text())
html = Path('/workspace/gratitude-day-sequence/preview/Gratitude-Farm.html').read_text()
data = json.loads(html.split('const DATA=', 1)[1].split(';</script>', 1)[0])
for uri, record in [(data['wateringVideo'], spec['wateringRecording']), (data['audio']['watering'], spec['looseAudio']['watering'])]:
    raw = base64.b64decode(uri.split(',', 1)[1])
    assert len(raw) == record['bytes'] and hashlib.sha256(raw).hexdigest() == record['sha256']
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':1000,'height':900})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:3000/', timeout=90000)
    page.wait_for_function('() => window.FarmDay?.status().ready', timeout=100000)
    page.evaluate("""() => {
        window.waterCalls=[];
        window.waterSources=[];
        const start=AudioBufferSourceNode.prototype.start;
        AudioBufferSourceNode.prototype.start=function(...args){
            if(this.buffer===engine.buffers.watering)waterSources.push({rate:this.playbackRate.value,detune:this.detune.value});
            return start.apply(this,args);
        };
        const play=engine.play.bind(engine);
        engine.play=(key,volume)=>{if(key==='watering')waterCalls.push({time:FarmDay.status().tick,pose:FarmDay.status().waterPose});return play(key,volume);};
        OutdoorMockup.enterFarm();
    }""")
    poses = set()
    end = time.monotonic()+12
    while page.evaluate("FarmDay.status().stage==='watering'"):
        state=page.evaluate('FarmDay.status()')
        poses.add(state['waterPose'])
        assert page.evaluate('FarmGround.clear(farmer.x,farmer.y) && farmer.x===118 && farmer.y===151 && !farmer.moving')
        if state['waterPose']=='day_water_12':
            page.locator('#screen').screenshot(path='/workspace/gratitude-day-sequence/review/new-watering-tomatoes.png')
        assert time.monotonic()<end
        page.wait_for_timeout(10)
    poses.discard(None)
    assert len(poses)>=15, poses
    calls=page.evaluate('waterCalls')
    assert len(calls)==3, calls
    assert page.evaluate('waterSources.length===3 && waterSources.every(s=>s.rate===1 && s.detune===0)')
    assert all(abs(calls[i]['time']-calls[i-1]['time']-spec['watering']['cycleDuration'])<.08 for i in range(1,len(calls))),calls
    assert page.evaluate('Math.abs(engine.buffers.watering.duration-0.977755102)<.0001')
    # Capture every actual runtime cutout for visual inspection and inspect the
    # recorded landing droplets in world coordinates, independently of the body.
    frames=page.evaluate("DATA.animalMotion.waterFrames.map(f=>({key:f.key,anchor:f.anchor_feet,uri:IM[f.key].toDataURL()}))")
    from io import BytesIO
    sheet=Image.new('RGB',(6*210,3*210),'#d6bed3')
    landing=[]
    for i,f in enumerate(frames):
        im=Image.open(BytesIO(base64.b64decode(f['uri'].split(',',1)[1]))).convert('RGBA')
        assert im.size==(70,70)
        if i==0:
            skin=sum(1 for y in range(27,37) for x in range(40,55) if (lambda c:c[3] and c[0]>120 and c[1]>90 and c[2]>65)(im.getpixel((x,y))))
            assert skin>35,('First frame must face the crops throughout the loop',skin)
        sheet.paste(im.resize((210,210),Image.Resampling.NEAREST),(i%6*210,i//6*210),im.resize((210,210),Image.Resampling.NEAREST))
        if i in [12,13,14]:
            for y in range(58,70):
                for x in range(70):
                    if im.getpixel((x,y))[3]: landing.append((118+x-f['anchor'][0],151+y-f['anchor'][1]))
    assert len(landing)>8,landing
    bg=Image.open(BytesIO(base64.b64decode(data['images']['farm'].split(',',1)[1]))).convert('RGB').resize((384,288),Image.Resampling.NEAREST)
    def plant_pixel(x,y):
        if not (90<=x<=110 and 145<=y<=164):return False
        r,g,b=bg.getpixel((x,y))
        return (g>r*1.05 and g>b*1.3) or (r>g*1.2 and r>b*1.8 and r>100)
    plant_hits=sum(plant_pixel(x,y) for x,y in landing)
    assert plant_hits/len(landing)>=.75,(plant_hits,len(landing),landing)
    sheet.save('/workspace/gratitude-day-sequence/review/new-watering-cutouts.png')
    assert not errors,errors
    browser.close()
report={'suppliedVideoSha256':spec['wateringRecording']['sha256'],'suppliedWavSha256':spec['looseAudio']['watering']['sha256'],'sourceBytesUnchanged':True,'nativeFrames':len(frames),'observedPoses':len(poses),'feetFixedOutsideCropBeds':[118,151],'lateDropletsOnVisibleTomatoPlant':plant_hits,'lateDropletCount':len(landing),'plantOverlapFraction':plant_hits/len(landing),'recordedDropletsReachTomatoes':True,'wateringCueCount':len(calls),'fullWavAtOriginalPitch':True,'noPageErrors':True}
(repo/'tools/gratitude-farm/WATERING-REFERENCE-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
