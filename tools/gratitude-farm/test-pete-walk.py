"""Verify imports and actual local-media playback without changing the farm preview."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil,subprocess,tempfile,time,zipfile,hashlib
repo=Path(__file__).resolve().parents[2]
sprite=next(Path('/workspace/attachments').glob('*/gfarm_part1_sprites.zip'))
video=next(Path('/workspace/attachments').glob('*/btn_title_640x480.mp4'))
with tempfile.TemporaryDirectory(prefix='pete-walk-',dir='/tmp')as tmp:
 root=Path(tmp)
 with zipfile.ZipFile(repo/'previews/Gratitude-Farm-Pete-Walking-Test.zip')as z:z.extractall(root)
 farm=root/'Gratitude-Farm-Outdoor-Mockup.html';farm.write_bytes(b'Owner outdoor mockup -- retain exactly.')
 def run(sources,okay=True):
  code="import {buildPeteWalk} from './tools/gratitude-farm/build-pete-walk.mjs';console.log(JSON.stringify(buildPeteWalk(process.cwd(),"+json.dumps({'sources':sources,'home':'/nonexistent'})+")));"
  r=subprocess.run(['node','--input-type=module','-e',code],cwd=root,text=True,capture_output=True)
  assert (r.returncode==0)==okay,(r.stdout,r.stderr)
  return json.loads(r.stdout.strip().splitlines()[-1])if okay else r
 output=root/'Pete-Walking-Comparison.html'
 run([],False);assert not output.exists()
 run([str(sprite)],False);assert not output.exists()
 shutil.copyfile(video,root/'btn_title_640x480 (1).mp4')
 shutil.copyfile(sprite,root/'gfarm_part1_sprites (1).zip')
 built=run([]);raw=output.read_bytes();assert hashlib.sha256(raw).hexdigest()==built['sha256']
 assert not run([])['changed']
 output.write_text('Owner test');run([],False);assert output.read_text()=='Owner test';output.write_bytes(raw)
 assert farm.read_bytes()==b'Owner outdoor mockup -- retain exactly.'
 spec=root/'tools/gratitude-farm/pete-walk/sources.json';data=json.loads(spec.read_text());saved=spec.read_bytes();next(iter(data['images'].values()))['sha256']='0'*64;spec.write_text(json.dumps(data));run([],False);assert output.read_bytes()==raw;spec.write_bytes(saved)
 (root/'btn_title_640x480 (1).mp4').write_bytes(b'wrong recording');run([],False);assert output.read_bytes()==raw
 with sync_playwright()as p:
  b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':1360,'height':900},offline=True);ctx.route('https://pete.test/**',lambda r:r.fulfill(body=raw,content_type='text/html'));page=ctx.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.goto('https://pete.test/',timeout=60000)
  end=time.monotonic()+60
  while not page.evaluate('window.PeteWalk?.status().ready'):
   assert time.monotonic()<end,(errors,page.locator('#detail').inner_text());page.wait_for_timeout(60)
  page.get_by_role('button',name='Pause',exact=True).click()
  assert page.evaluate('PeteWalk.status().frames')=={'front':16,'back':24}
  keys=['hmGratitudeOutdoorMockup.v1','hmGratitude.v1','hmGratitudeCowStudy.v1']
  page.evaluate('(keys)=>keys.forEach(k=>localStorage.setItem(k,"existing "+k))',keys)
  checked={}
  for name,count,hold in [('front',16,2),('back',24,3)]:
   page.select_option('#clip',name);seen=set();reference_hashes=set()
   for i in range(count):
    page.locator('#timeline').fill(str(i));page.locator('#timeline').dispatch_event('input');s=page.evaluate('PeteWalk.status()');assert s['frame']==i and not s['playing'];seen.add(s['pose'])
    reference_hashes.add(page.evaluate('document.querySelector("#reference").toDataURL()'))
    # The complete dark boot remains visible near the ground in every pose.
    boots=page.evaluate('''(()=>{const p=candidate.getImageData(140,110,40,16).data;let n=0;for(let i=0;i<p.length;i+=4)if(Math.max(p[i],p[i+1],p[i+2])<100&&Math.max(p[i],p[i+1],p[i+2])-Math.min(p[i],p[i+1],p[i+2])<35)n++;return n;})()''')
    assert boots>4,(name,i,boots)
   assert seen==set(range(8));assert len(reference_hashes)>count*.8
   page.get_by_role('button',name='Next frame',exact=True).click();assert page.evaluate('PeteWalk.status().frame')==0
   page.get_by_role('button',name='Previous frame',exact=True).click();assert page.evaluate('PeteWalk.status().frame')==count-1
   checked[name]={'recordedFrames':count,'stridePhases':sorted(seen),'distinctRecordedFrames':len(reference_hashes)}
  page.select_option('#speed','0.25');assert page.evaluate('PeteWalk.status().speed')==.25
  page.locator('#marker').uncheck();page.get_by_role('button',name='Play',exact=True).click();page.wait_for_timeout(400);assert page.evaluate('PeteWalk.status().playing');page.get_by_role('button',name='Pause',exact=True).click();pos=page.evaluate('PeteWalk.status().frame');page.wait_for_timeout(200);assert page.evaluate('PeteWalk.status().frame')==pos
  assert page.evaluate('(keys)=>keys.every(k=>localStorage.getItem(k)==="existing "+k)',keys)
  assert page.evaluate('document.querySelectorAll("audio").length')==0
  page.set_viewport_size({'width':680,'height':900});page.wait_for_timeout(100);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.reload(timeout=60000);assert page.evaluate('(keys)=>keys.every(k=>localStorage.getItem(k)==="existing "+k)',keys)
  assert not errors,errors;assert [u for u in requests if not u.startswith('blob:')]==['https://pete.test/','https://pete.test/'],requests
  b.close()
 report={'offline':True,'missingOrModifiedMediaStopBeforeWrite':True,'numberedFilenamesSupported':True,'identicalBuildSafe':True,'unknownComparisonRetained':True,'outdoorHTMLUntouched':True,'storageUntouched':True,'actualGameVideoFramesUsed':True,'completeNativePNGSilhouettesUsed':True,'bootsVisibleInAllPhases':True,'pauseSlowMotionAndFrameStepsWork':True,'mobileFits':True,'noExternalRequests':True,'noPageErrors':True,'clips':checked,'limitations':['Closest available PNG poses; not all eight directional cycles.','Visual comparison for review; the outdoor mockup is not updated.','Idle, pickup, heart and cluck-only revisions remain queued.']}
 (repo/'tools/gratitude-farm/PETE-WALK-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
