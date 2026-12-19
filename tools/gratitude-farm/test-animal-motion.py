"""Private-media importer, motion, grounding and storage checks for the separate mockup."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64,hashlib,json,shutil,subprocess,tempfile,time,zipfile
repo=Path(__file__).resolve().parents[2]
source=Path('/workspace/gratitude-outdoor-mockup/Gratitude-Farm-Outdoor-Mockup.html').read_bytes()
inputs=[str(next(Path('/workspace/attachments').glob('*/'+name)))for name in ['gfarm_part1_sprites.zip','gfarm_part4_animals.zip']]
def embedded(raw):return json.loads(raw.decode().split('const DATA=',1)[1].split(';</script>',1)[0])
with tempfile.TemporaryDirectory(prefix='farm-animals-',dir='/tmp')as tmp:
 root=Path(tmp)
 with zipfile.ZipFile(repo/'previews/Gratitude-Farm-Animal-Motion-Mockup.zip')as z:z.extractall(root)
 shutil.copyfile(repo/'tools/gratitude-farm/build-local.mjs',root/'tools/gratitude-farm/build-local.mjs')
 original=root/'Gratitude-Farm-Outdoor-Mockup.html';output=root/'Gratitude-Farm-Animal-Motion-Mockup.html'
 def run(sources,okay=True):
  code="import {buildAnimalMotion} from './tools/gratitude-farm/build-animal-motion.mjs';console.log(JSON.stringify(buildAnimalMotion(process.cwd(),"+json.dumps({'sources':sources,'home':'/nonexistent'})+")));"
  p=subprocess.run(['node','--input-type=module','-e',code],cwd=root,text=True,capture_output=True)
  assert (p.returncode==0)==okay,(p.stdout,p.stderr)
  return json.loads(p.stdout.strip().splitlines()[-1])if okay else p
 run(inputs,False);assert not output.exists()
 original.write_text('Unrecognized owner farm');run(inputs,False);assert original.read_text()=='Unrecognized owner farm'and not output.exists()
 original.write_bytes(source);run([],False);assert not output.exists()and original.read_bytes()==source
 spec=root/'tools/gratitude-farm/animal-motion/sources.json';saved=spec.read_bytes();s=json.loads(saved);next(iter(s['images'].values()))['sha256']='0'*64;spec.write_text(json.dumps(s));run(inputs,False);assert not output.exists();spec.write_bytes(saved)
 result=run(inputs);private=output.read_bytes();assert result['approvedFarmUnchanged']and original.read_bytes()==source
 assert not run(inputs)['changed']
 output.write_text('Another owner mockup');run(inputs,False);assert output.read_text()=='Another owner mockup'and original.read_bytes()==source;output.write_bytes(private)
 old,new=embedded(source),embedded(private)
 for key in ['walk','motion','idleDown','idleUp','brush','fontIndices','fontPalette','charmap']:assert old[key]==new[key],key
 for key,uri in old['images'].items():assert new['images'][key]==uri,key
 original_app=source.decode().rsplit('<script>',1)[1].split('</script>',1)[0];assert hashlib.sha256(original_app.encode()).hexdigest()==json.loads(saved)['baseAppSha256'];assert original_app in private.decode()
 with sync_playwright()as p:
  browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=browser.new_context(viewport={'width':1000,'height':900},offline=True);ctx.route('https://animals.test/**',lambda r:r.fulfill(body=private,content_type='text/html'))
  ctx.add_init_script("""for(const key of ['hmGratitudeOutdoorMockup.v1','hmGratitude.v1','hmGratitudeCowStudy.v1'])localStorage.setItem(key,JSON.stringify({joys:['Already saved','',''],muted:true}));window.mockupWrites=[];const write=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){mockupWrites.push(k);return write.call(this,k,v);};""")
  page=ctx.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.goto('https://animals.test/',timeout=60000)
  def wait(expr,timeout=40):
   end=time.monotonic()+timeout
   while not page.evaluate(expr):
    assert time.monotonic()<end,(expr,errors,page.locator('#help').inner_text());page.wait_for_timeout(60)
  wait('window.FarmAnimalMockup?.status().ready');assert page.evaluate('OutdoorMockup.status().phase')=='farm'
  expected={'cow','sheep','hen','hen2','horse','dog'};poses={key:set()for key in expected};pictures=set();stretch=False;end=time.monotonic()+13
  while time.monotonic()<end:
   state=page.evaluate('FarmAnimalMockup.status()');assert {a['id']for a in state['animals']}==expected
   for a in state['animals']:poses[a['id']].add(a['pose'])
   stretch=stretch or bool(state['peteEmote']);pictures.add(hashlib.sha256(page.locator('canvas').screenshot()).hexdigest());page.wait_for_timeout(120)
  state=page.evaluate('FarmAnimalMockup.status()');assert all(len(p)>1 for p in poses.values()),poses;assert all(a['moved']>1 for a in state['animals']),state;assert stretch;assert len(pictures)>15
  grounding=page.evaluate("""(()=>{const out=[];for(const a of animals){const p=DATA.animalMotion.poses[a.key],im=IM[a.key],ctx=im.getContext('2d'),data=ctx.getImageData(0,Math.max(0,im.height-2),im.width,Math.min(2,im.height)).data;let alpha=0;for(let i=3;i<data.length;i+=4)alpha=Math.max(alpha,data[i]);out.push({id:a.id,feetAtGround:p.anchor[1]===im.height-1,opaqueFoot:alpha>40,onYard:a.id==='dog'||pointInside(a.x,a.y)});}return out;})()""")
  assert all(a['feetAtGround']and a['opaqueFoot']and a['onYard']for a in grounding),grounding
  page.get_by_role('button',name='Pause animals',exact=True).click();page.wait_for_timeout(100);frozen=page.evaluate('FarmAnimalMockup.status().animals');picture=page.locator('canvas').screenshot();page.wait_for_timeout(300);assert page.evaluate('FarmAnimalMockup.status().animals')==frozen;assert page.locator('canvas').screenshot()==picture
  # The approved four-direction controller retains its pace and world displacement.
  moves=page.evaluate("""(()=>{const out=[];for(const [key,x,y]of [['ArrowDown',181,150],['ArrowUp',257,188],['ArrowRight',190,188],['ArrowLeft',270,148]]){care=null;route=[];pendingAnimal=null;keys.clear();farmer.x=x;farmer.y=y;farmer.distance=0;canvas.dispatchEvent(new KeyboardEvent('keydown',{key,bubbles:true}));walk(.1);out.push({key,dx:farmer.x-x,dy:farmer.y-y,distance:farmer.distance});canvas.dispatchEvent(new KeyboardEvent('keyup',{key,bubbles:true}));}return out;})()""")
  assert all(10<a['distance']<10.1 and abs(abs(a['dx'])-2*abs(a['dy']))<.00001 for a in moves),moves
  page.get_by_role('button',name='Reset scene',exact=True).click();page.locator('canvas').focus();page.get_by_role('textbox',name="Today's joy",exact=True).fill('Preview text stays in memory.');page.get_by_role('textbox',name="Today's joy",exact=True).press('Enter');page.wait_for_timeout(100)
  assert page.evaluate('mockupWrites')==[]
  assert page.evaluate("JSON.parse(localStorage.getItem('hmGratitudeOutdoorMockup.v1')).joys[0]")=='Already saved'
  page.get_by_role('button',name='Resume animals',exact=True).click();before=page.evaluate('FarmAnimalMockup.status().clock');page.wait_for_timeout(400);assert page.evaluate('FarmAnimalMockup.status().clock')>before+.2
  assert not page.evaluate('DATA.titleVideo||Object.keys(DATA.audio).length||titlePlayback')
  assert not errors,errors;assert [u for u in requests if not u.startswith('blob:')]==['https://animals.test/'],requests
  browser.close()
 assert original.read_bytes()==source
 report={'separateMockup':True,'approvedHTMLRetainedByteForByte':True,'approvedWalkingCodeFramesCadenceAndAnchorsUnchanged':True,'missingOrModifiedSourcesStopBeforeWrite':True,'unknownFilesRetained':True,'identicalRebuildSafe':True,'allSixAnimalsUseMultiplePosesAndTakeSteps':True,'distinctRenderedFrames':len(pictures),'nativePeteIdleGestureObserved':stretch,'feetAndShadowsUseGroundAnchors':grounding,'pauseResumeAndResetWork':True,'fourDirectionWalkingDisplacements':moves,'noStorageWritesEvenWhenTypingAndLogging':True,'opensDirectlyInYard':True,'silentVisualMockup':True,'offlineNoExternalRequests':True,'noPageErrors':True,'limitations':['Dog frames are cut from compressed owner-supplied footage.','Short selected-pose cycles are a visual draft; feeding, pickups, diary and hot-spring flow are not added.']}
 (repo/'tools/gratitude-farm/ANIMAL-MOTION-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
