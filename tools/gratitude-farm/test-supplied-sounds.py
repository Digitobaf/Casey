"""Check authoritative WAV import and real walking playback without changing gait."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import ast,base64,hashlib,json,shutil,time
repo=Path(__file__).resolve().parents[2];spec=json.loads((repo/'tools/gratitude-farm/day-sequence/sources.json').read_text());root=Path('/workspace/gratitude-day-sequence/preview');new=(root/'Gratitude-Farm.html').read_text()
def data(text):return json.loads(text.split('const DATA=',1)[1].split(';</script>',1)[0])
old=(root/('Gratitude-Farm.html.before-revisions-'+spec['replaceablePrograms'][-1][:12]+'.bak')).read_text();before,after=data(old),data(new)
for k in ['walk','motion','idleDown','idleUp','brush','fontIndices','fontPalette','charmap','titleVideo']:assert before[k]==after[k],k
checks={}
for key,r in spec['looseAudio'].items():
 b=base64.b64decode(after['audio'][key].split(',')[1]);assert len(b)==r['bytes']and hashlib.sha256(b).hexdigest()==r['sha256'];checks[key]={'file':r['name'],'sha256':r['sha256'],'originalBytesRetained':True}
assert 'step_native'not in after['audio']
cs=json.loads((repo/'tools/gratitude-farm/chicken-study/sources.json').read_text());approved=json.loads((repo/'tools/gratitude-farm/chicken-study/APPROVAL.json').read_text());payload=json.dumps({k:cs[k]for k in ['frames','cycles','motion']},sort_keys=True,separators=(',',':')).encode();assert hashlib.sha256(payload).hexdigest()==approved['framesCyclesMotionSha256']
for p in ['tools/gratitude-farm/test-day-sequence.py','tools/gratitude-farm/build-day-sequence.mjs']:
 if p.endswith('.py'):ast.parse((repo/p).read_text())
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);c=b.new_context(viewport={'width':1000,'height':900});page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://127.0.0.1:3000/',timeout=90000);end=time.monotonic()+100
 while not page.evaluate('window.FarmDay?.status().ready'):
  assert time.monotonic()<end,(errors,page.locator('#help').inner_text());page.wait_for_timeout(80)
 buffers=page.evaluate("Object.fromEntries(['step','walk_loop','run_loop','jump'].map(k=>[k,{duration:engine.buffers[k].duration,channels:engine.buffers[k].numberOfChannels}]))")
 for k,seconds in [('step',.45),('walk_loop',5.3),('run_loop',6.4146666667),('jump',.8)]:assert abs(buffers[k]['duration']-seconds)<.0001 and buffers[k]['channels']==2,buffers
 page.evaluate("""(()=>{window.suppliedFootfalls=[];const start=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...args){if(this.buffer===engine.buffers.step)suppliedFootfalls.push({rate:this.playbackRate.value,detune:this.detune.value,duration:this.buffer.duration});return start.apply(this,args);};})()""")
 end=time.monotonic()+40
 while page.evaluate('FarmStartup.status().mode')!='prompt':
  assert time.monotonic()<end,(errors,page.evaluate('FarmStartup.status()'));page.wait_for_timeout(80)
 page.locator('#title-controls').click()
 end=time.monotonic()+12
 while page.evaluate('FarmDay.status().stage')!='joy':
  assert time.monotonic()<end,(errors,page.evaluate('FarmDay.status()'));page.wait_for_timeout(80)
 page.evaluate('farmer.x=185;farmer.y=151;farmer.distance=0;keys.clear();care=null;route=[];pendingAnimal=null;');page.locator('#screen').focus();page.keyboard.down('ArrowDown');page.wait_for_timeout(1250);page.keyboard.up('ArrowDown');page.wait_for_timeout(100);calls=page.evaluate('suppliedFootfalls');assert calls and all(c['rate']==1 and c['detune']==0 and abs(c['duration']-.45)<.0001 for c in calls),calls
 count=len(calls);page.wait_for_timeout(600);assert len(page.evaluate('suppliedFootfalls'))==count
 assert not any(k in page.evaluate('OutdoorMockup.status().audioEvents')for k in ['run_loop','jump','walk_loop']);assert page.evaluate('OutdoorMockup.status().walkOnly')
 page.get_by_role('button',name='Sound on',exact=True).click();assert page.evaluate('muted&&engine.gain.gain.value===0');page.get_by_role('button',name='Sound off',exact=True).click();assert page.evaluate('!muted&&engine.gain.gain.value===.5')
 assert not errors,errors;b.close()
report={'uploadedAudio':checks,'decodedBuffers':buffers,'actualFootfallSources':calls,'noPitchOrDetuneChanges':True,'footfallsStopWhenWalkingStops':True,'walkingOnlyPreserved':True,'runningAndJumpingNotTriggeredByFarmWalking':True,'approvedChickenFramesCyclesAndCadenceRetained':True,'approvedPeteWalkingDataUnchanged':True,'muteWorks':True,'noPageErrors':True}
(repo/'tools/gratitude-farm/SUPPLIED-SOUNDS-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
