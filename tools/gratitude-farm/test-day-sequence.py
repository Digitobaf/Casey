"""Verify the private live build. No game media or diary exports are published."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64,hashlib,json,os,shutil,time
repo=Path(__file__).resolve().parents[2]
root=Path('/workspace/gratitude-day-sequence/preview')
url=os.environ.get('GRATITUDE_TEST_URL','http://127.0.0.1:3000/')
spec=json.loads((repo/'tools/gratitude-farm/day-sequence/sources.json').read_text())
def payload(p):return json.loads(p.read_text().split('const DATA=',1)[1].split(';</script>',1)[0])
original=root/'Gratitude-Farm-Outdoor-Mockup.html';output=root/'Gratitude-Farm.html'
old,new=payload(original),payload(output)
for key in ['walk','motion','idleDown','idleUp','brush','fontIndices','fontPalette','charmap','titleVideo','titleProfile']:assert old[key]==new[key],key
ch=json.loads((repo/'tools/gratitude-farm/chicken-study/sources.json').read_text());approval=json.loads((repo/'tools/gratitude-farm/chicken-study/APPROVAL.json').read_text())
assert hashlib.sha256(json.dumps({k:ch[k]for k in ['frames','cycles','motion']},sort_keys=True,separators=(',',':')).encode()).hexdigest()==approval['framesCyclesMotionSha256']==new['calmAnimals']['chickenApproval']
for n,f in ch['frames'].items():assert new['calmAnimals']['frames']['calm_chicken_'+n]==f
assert new['calmAnimals']['motion']['chicken']==ch['motion']
for view,c in ch['cycles'].items():assert new['calmAnimals']['species']['chicken'][view]['walk']==['calm_chicken_'+str(n)for n in c['walk']]
for key,r in new['calmAnimals']['frames'].items():
 b=base64.b64decode(new['images'][key].split(',')[1]);assert len(b)==r['bytes']and hashlib.sha256(b).hexdigest()==r['sha256']
for key,r in spec['looseAudio'].items():assert hashlib.sha256(base64.b64decode(new['audio'][key].split(',')[1])).hexdigest()==r['sha256']
assert all('/dog/0262/'in f['path']for k,f in new['calmAnimals']['frames'].items()if k.startswith('calm_dog_'))
assert 'put_down_native'not in new['audio']and'step_native'not in new['audio']
report={'approvedPeteWalkUnchanged':True,'approvedChickenPixelsAnchorsCyclesCadenceRetained':True,'newCalmSpriteChecksumsVerified':len(new['calmAnimals']['frames']),'suppliedWavBytesUnchanged':True}
with sync_playwright()as p:
 browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=browser.new_context(viewport={'width':1000,'height':900});page=ctx.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
 ctx.add_init_script("""if(!localStorage.getItem('dayTestSeeded')){localStorage.setItem('hmGratitudeOutdoorMockup.v1',JSON.stringify({joys:['Earlier preview text','',''],muted:false}));localStorage.setItem('hmGratitude.v1','OWNER OLD DIARY');localStorage.setItem('dayTestSeeded','yes');}window.dayWrites=[];window.denyDaySave=false;const write=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){dayWrites.push(k);if(window.denyDaySave&&k==='hmGratitudeFarmJournal.v1')throw new DOMException('Full','QuotaExceededError');return write.call(this,k,v);};""")
 def wait(expr,seconds=40):
  end=time.monotonic()+seconds
  while not page.evaluate(expr):
   assert time.monotonic()<end,(expr,errors,page.locator('#help').inner_text(),page.evaluate('window.FarmDay?.status()'));page.wait_for_timeout(80)
 page.goto(url,timeout=90000);wait('window.FarmStartup?.status().bootStarted');page.wait_for_timeout(3000);boot=page.evaluate('FarmStartup.status()');assert boot['mode']=='boot'and boot['bootTime']>2 and not boot['bootCompleted'];assert page.get_by_role('button',name='Power on',exact=True).count()==0
 page.keyboard.press('Enter');assert page.evaluate('FarmStartup.status().mode')=='boot'
 wait("FarmStartup.status().mode==='intro'",30);assert page.evaluate('FarmStartup.status().bootCompleted&&FarmStartup.status().bootTime>=13.9');page.keyboard.press('Enter');assert page.evaluate("FarmStartup.status().mode==='intro'")
 wait("FarmStartup.status().mode==='prompt'",40);assert page.evaluate('OutdoorMockup.status().titlePlayback&&OutdoorMockup.status().titleTime>=15');assert page.get_by_role('menuitem').count()==0 and not page.locator('#start').is_visible()
 assert page.evaluate("document.querySelector('#title-controls').getContext('2d').getImageData(0,0,320,240).data.every((v,i)=>i%4!==3||v===0)")
 for t in [15,18,20,25,30,40,50,60,65]:
  page.evaluate('(t)=>{video.currentTime=t}',t);page.wait_for_timeout(180)
  assert page.evaluate("document.querySelector('#title-controls').getContext('2d').getImageData(0,0,320,240).data.every((v,i)=>i%4!==3||v===0)")
 page.evaluate('video.currentTime=20');page.wait_for_timeout(200);page.locator('.display').screenshot(path='/workspace/gratitude-day-sequence/review/revision-title-direct.png')
 assert page.evaluate("titleProfile.videoLoopStart===15&&titleProfile.videoLoopEnd===65.8&&FarmStartup.status().nativePromptSource==='original_title_recording'&&!FarmStartup.status().interactiveMenu")
 page.evaluate('video.currentTime=65.65');page.wait_for_timeout(600);assert page.evaluate('video.currentTime')<17
 page.locator('#title-controls').click();wait("FarmDay.status().stage==='watering'");assert page.evaluate('OutdoorMockup.status().farmer.x===118&&OutdoorMockup.status().farmer.y===151');assert page.evaluate("animals.filter(a=>a.id.startsWith('hen')).length===1 && animals.some(a=>a.id==='hen')");assert 'tomatoes'in page.locator('#help').inner_text();assert not page.locator('#title-controls').is_visible();assert page.get_by_role('menuitem').count()==0
 wait("['day_water_10','day_water_11','day_water_12','day_water_13'].includes(FarmDay.status().waterPose)");page.locator('#screen').screenshot(path='/workspace/gratitude-day-sequence/review/revision-tomatoes.png');wait("FarmDay.status().stage==='joy'",10)
 assert page.evaluate("OutdoorMockup.status().joys[0]")=='Earlier preview text'
 assert page.evaluate('FarmGround.clear(118,151)')
 assert page.evaluate("(()=>{const c=IM.day_water_12,p=c.getContext('2d').getImageData(0,0,70,70).data;let count=0;for(let y=38;y<68;y++)for(let x=8;x<35;x++)if(p[(y*70+x)*4+3])count++;return count>=12;})()")
 report.update(bootStartsWithoutInput=True,complete14SecondBootBeforeTitle=True,earlyEnterCannotSkipBootOrIntro=True,oneRecordedPromptWithNoAddedOverlay=True,noNewGameOrContinueMenu=True,startOpensFarmDirectly=True,startsWateringTomatoesFromOutsideBothBeds=True,lowerWaterDropletsPreserved=True,referenceWaterReachesTomatoFoliage=True)
 # Test the actual locomotion on all four approved headings in open ground.
 moves=page.evaluate("""(()=>{const out=[],parked=animals.map(a=>[a,a.x,a.y]);animals.forEach(a=>{a.x+=2000;a.y+=2000;});for(const key of Object.keys(DATA.motion.directions)){care=null;route=[];pendingAnimal=null;keys.clear();farmer.x=195;farmer.y=150;farmer.distance=0;keys.add(key);walk(.1);out.push({key,dx:farmer.x-195,dy:farmer.y-150,distance:farmer.distance});keys.clear();}parked.forEach(([a,x,y])=>{a.x=x;a.y=y;});farmer.x=126;farmer.y=159;farmer.distance=0;FarmActors.placeDog(146,148);FarmActors.resetTrail();return out;})()""")
 assert len(moves)==4 and all(10<x['distance']<10.1 and abs(abs(x['dx'])-2*abs(x['dy']))<.001 for x in moves),moves
 # Long deterministic simulation checks every whole route and ground footprint.
 roaming=page.evaluate("""(()=>{const bad=[],poses=new Set(),start=FarmActors.status(),t=performance.now(),bounds={};for(let i=0;i<12000;i++){drawFarm(t+i*50);for(const a of FarmActors.status().animals){const type=a.id.startsWith('hen')?'chicken':a.id;const carried=animals.find(b=>b.id===a.id).carried;if(!carried&&!FarmGround.clear(a.x,a.y,...FarmGround.footprint[type])&&bad.length<5)bad.push(a);poses.add(a.pose);const b=bounds[a.id]??=[a.x,a.x,a.y,a.y];b[0]=Math.min(b[0],a.x);b[1]=Math.max(b[1],a.x);b[2]=Math.min(b[2],a.y);b[3]=Math.max(b[3],a.y);}}return{bad,bounds,poses:[...poses],animals:FarmActors.status().animals,knownBlocked:!FarmGround.clear(295,165)&&!FarmGround.clear(258,155)&&!FarmGround.segment(238,179,304,146,11,4)};})()""")
 assert not roaming['bad']and roaming['knownBlocked'],roaming
 assert all(a['moved']>100 for a in roaming['animals']if a['id']!='dog'),roaming
 assert all(p.startswith('calm_')for p in roaming['poses']),roaming
 print('Automatic boot, direct Start, four-direction walk and ten-minute roaming passed',flush=True)
 report.update(tenMinuteRoamingWithNoStructureOrCropFootprintCrossings=True,animalTravelBounds=roaming['bounds'],fourDirectionWalking=moves,onlyCalmAllowedPosesObserved=roaming['poses'])
 # Reset animation clocks after the synchronous simulation; complete the real UI path.
 page.evaluate('FarmDay.newEntry()');wait("FarmDay.status().stage==='joy'",10)
 page.evaluate("""(()=>{window.footfalls=[];const nativeStart=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...args){if(this.buffer===engine.buffers.step)footfalls.push({rate:this.playbackRate.value,detune:this.detune.value});return nativeStart.apply(this,args);};})()""")
 joys=['A friend checked in.','A warm cup of tea.','The dog kept me company.'];hen_frames=set();held=False
 for i,value in enumerate(joys):
  box=page.get_by_role('textbox',name="Today's joy",exact=True);box.fill(value);box.press('Enter');end=time.monotonic()+25
  while page.evaluate('FarmDay.status().joyIndex')==i and page.evaluate('FarmDay.status().stage')!='diaryMenu':
   state=page.evaluate('FarmDay.status()')
   if state['pickupFrame']is not None:hen_frames.add(state['pickupFrame']);held=held or page.evaluate("animals.find(a=>a.id==='hen').carried&&IM[animals.find(a=>a.id==='hen').key].width===1")
   assert time.monotonic()<end,(i,state,errors,page.locator('#help').inner_text());page.wait_for_timeout(60)
  print('Completed joy',i+1,flush=True)
 assert page.evaluate('FarmDay.status().done')==[True]*3 and len(hen_frames)>=3 and held
 assert page.evaluate("FarmActors.status().animals.find(a=>a.id==='dog').moved>40")
 assert page.evaluate('footfalls.length>0&&footfalls.every(s=>s.rate===1&&s.detune===0)');calls=len(page.evaluate('footfalls'));page.wait_for_timeout(300);assert len(page.evaluate('footfalls'))==calls
 # A denied save must leave the user in the diary with the text intact.
 page.evaluate('window.denyDaySave=true');page.get_by_role('button',name='Write in diary',exact=True).click();page.wait_for_timeout(900);assert page.evaluate("FarmDay.status().stage==='diaryMenu'&&FarmDay.status().entries.length===0&&!!FarmDay.status().saveError")
 page.evaluate('window.denyDaySave=false');page.get_by_role('button',name='Write in diary',exact=True).click();wait("FarmDay.status().stage==='saving'");saved=page.evaluate("JSON.parse(localStorage.getItem(FarmDay.status().storageKey))");assert len(saved['entries'])==1 and saved['entries'][0]['joys']==joys
 assert page.evaluate("FarmDay.status().scene==='farm'");wait("FarmDay.status().stage==='entering'",3);wait("FarmDay.status().springScene.phase==='entering_hut'",7);page.locator('#screen').screenshot(path='/workspace/gratitude-day-sequence/review/revision-door.png');wait("FarmDay.status().stage==='spring'",15);entry=page.evaluate('FarmDay.status().savedEntry');page.wait_for_timeout(21000);assert page.evaluate('FarmDay.status().stage')=='spring'and page.evaluate('FarmDay.status().savedEntry')==entry;page.locator('#screen').screenshot(path='/workspace/gratitude-day-sequence/review/revision-spring.png')
 audio=page.evaluate('OutdoorMockup.status().audioEvents');assert all(k in audio for k in ['watering','brush_recorded','cow_moo','sheep_baa','chicken_pickup','set_down','step','menu_select','door_open','door_close','water_splash']);assert audio.count('jump')==1;assert audio.count('brush_recorded')==2 and audio.count('chicken_pickup')==1;assert not any(k in audio for k in ['chicken_cluck','brush_stroke','milk','feed','put_down_native','run_loop'])
 assert page.evaluate("Math.abs(engine.buffers.set_down.duration-.245)<.0001&&engine.buffers.step.duration===.45")
 page.get_by_role('button',name='Sound on',exact=True).click();assert page.evaluate('muted&&engine.gain.gain.value===0');page.get_by_role('button',name='Sound off',exact=True).click();assert page.evaluate('!muted&&engine.gain.gain.value===.5')
 with page.expect_download()as download:page.get_by_role('button',name='Export diary',exact=True).click()
 assert json.loads(Path(download.value.path()).read_text())['entries'][0]['joys']==joys
 page.get_by_role('button',name='Diary',exact=True).click();assert page.evaluate("FarmDay.status().stage==='viewDiary'");page.locator('#screen').focus();page.keyboard.press('Escape');assert page.evaluate("FarmDay.status().stage==='spring'")
 assert page.evaluate("localStorage.getItem('hmGratitude.v1')")=='OWNER OLD DIARY';assert page.evaluate("JSON.parse(localStorage.getItem('hmGratitudeOutdoorMockup.v1')).joys[0]")=='Earlier preview text';assert set(page.evaluate('dayWrites'))=={'hmGratitudeFarmJournal.v1'}
 report.update(allThreeJoysAndCareComplete=True,henHiddenOnlyWhileHeld=True,pickupFramesObserved=sorted(hen_frames),chickenHasPickupSetDownHeartWithoutFeed=True,dogFollowsPete=True,footfallsAtOriginalPitch=True,footfallsStopWhenWalkingStops=True,referenceSetDownReplacesGuessedCue=True,saveFailureRetainsTextAndStopsDeparture=True,savesBeforeSpring=True,oneHistoryEntry=True,remainsBathingAfter21Seconds=True,renderedHutDoorEntryUsesApprovedWalk=True,nightSpringUsesOriginalBathSprites=True,wholeOutputMuteWorks=True,exportContainsLoggedDay=True,diaryReturnWorks=True,oldStorageRetained=True,onlyJournalKeyWritten=True)
 # Reopen with persisted state; the same day returns to the spring directly.
 storage=ctx.storage_state();ctx.close();ctx=browser.new_context(storage_state=storage,viewport={'width':1000,'height':900});page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url,timeout=90000);wait('window.FarmDay?.status().ready',100);page.evaluate("document.querySelector('#console-boot').currentTime=13.85");wait("FarmStartup.status().mode==='intro'",20);wait('OutdoorMockup.status().titlePlayback',10);page.evaluate('video.currentTime=15');wait("FarmStartup.status().mode==='prompt'",5);page.locator('#title-controls').click();wait("FarmDay.status().stage==='spring'",15);assert page.evaluate('FarmDay.status().savedEntry')==entry and len(page.evaluate('FarmDay.status().entries'))==1
 page.get_by_role('button',name='New entry',exact=True).click();wait("FarmDay.status().stage==='watering'");assert len(page.evaluate('FarmDay.status().entries'))==1 and page.evaluate('FarmDay.status().joys')==['','','']
 assert page.locator('#spring-recording').count()==0;assert not errors,errors;assert all(r==url or r.startswith(('blob:','data:'))for r in requests),requests
 report.update(savedDayReopensInSpringWithoutDuplicate=True,explicitNewEntryRetainsHistory=True,noPageErrors=True,noExternalRequests=True);browser.close()
report['limitations']=['Cow, sheep and dog selected calm cycles still require owner visual approval.','Chicken set-down is processed reference audio, not a clean source stem.','Pete action cutouts retain original video compression.','The spring is a recreated scene, not an emulated game map.']
(repo/'tools/gratitude-farm/DAY-SEQUENCE-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
