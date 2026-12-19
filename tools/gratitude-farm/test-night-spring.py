"""Test the recreated scene through saving, hut entry and persistent bathing."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
from io import BytesIO
import base64,hashlib,json,shutil,time
repo=Path(__file__).resolve().parents[2];spec=json.loads((repo/'tools/gratitude-farm/day-sequence/sources.json').read_text());art=spec['bundledImages']['spring_night'];raw=(repo/'tools/gratitude-farm/day-sequence'/art['path']).read_bytes();assert len(raw)==art['bytes']and hashlib.sha256(raw).hexdigest()==art['sha256']
report={'generatedNightArtSha256':art['sha256']}
with sync_playwright()as p:
 browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);page=browser.new_page(viewport={'width':1000,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.add_init_script("""(()=>{const d=new Date(),date=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');localStorage.setItem('hmGratitudeFarmJournal.v1',JSON.stringify({version:1,entries:[],draft:{id:'night-entry-test',date,joys:['A friend checked in.','A warm drink.','A quiet evening.'],done:[true,true,true]},muted:false}));localStorage.setItem('other-program-sentinel','KEEP');})()""")
 page.goto('http://127.0.0.1:3000/',timeout=90000)
 def wait(expr,seconds=40):
  end=time.monotonic()+seconds
  while not page.evaluate(expr):
   assert time.monotonic()<end,(expr,errors,page.evaluate('window.FarmDay?.status()'));page.wait_for_timeout(35)
 wait('window.FarmDay?.status().ready',100);assert page.locator('#spring-recording').count()==0;assert page.evaluate("!('springVideo'in DATA)")
 brightness=page.evaluate("""(()=>{const c=document.createElement('canvas');c.width=W;c.height=H;const q=c.getContext('2d');q.drawImage(IM.spring_night,0,0,W,H);const mean=(x,y,w,h)=>{const a=q.getImageData(x,y,w,h).data;let sum=0;for(let i=0;i<a.length;i+=4)sum+=(a[i]+a[i+1]+a[i+2])/3;return sum/(w*h);};return{pool:mean(210,120,30,20),path:mean(210,230,30,20)};})()""")
 assert brightness['pool']>160 and brightness['pool']>brightness['path']*2,brightness
 page.evaluate('OutdoorMockup.enterFarm()');assert page.evaluate("FarmDay.status().stage==='diaryMenu'");page.get_by_role('button',name='Write in diary',exact=True).click();wait("FarmDay.status().stage==='saving'");assert len(page.evaluate('FarmDay.status().entries'))==1;assert page.evaluate("FarmDay.status().scene==='farm'")
 wait("FarmDay.status().stage==='entering'",4);phases=[];captured=set();walk_keys=set();inward=False;jump_samples=[];brightness_samples=[];door_views={};outward_pixels=None;wall_changed=None;closed_changed=None;front_hat=None;end=time.monotonic()+15
 while page.evaluate("FarmDay.status().stage!=='spring'"):
  s=page.evaluate('FarmDay.status().springScene');name=s['phase']
  if not phases or phases[-1]!=name:phases.append(name)
  q=spec['springScene']['doorQuad'];panels=s['doorPanels'];assert panels[0][0]==q[0]and panels[0][3]==q[3]and panels[1][1]==q[1]and panels[1][2]==q[2],panels
  mid_top=q[0][1]+(q[1][1]-q[0][1])*spec['springScene']['doorSplit'];mid_bottom=q[3][1]+(q[2][1]-q[3][1])*spec['springScene']['doorSplit']
  assert abs(panels[0][2][1]-panels[0][1][1]-(mid_bottom-mid_top))<.001
  assert abs(panels[1][3][1]-panels[1][0][1]-(mid_bottom-mid_top))<.001
  if name=='opening_doors':
   band=min(3,int(s['doorOpen']*4))
   if band not in door_views:door_views[band]=Image.open(BytesIO(base64.b64decode(page.evaluate('canvas.toDataURL()').split(',')[1]))).crop((38,118,108,196))
  if name=='entering_hut'and outward_pixels is None:
   assert min(p[0]for p in panels[0])<q[0][0]-10,panels
   changes=page.evaluate("""()=>{const c=document.createElement('canvas');c.width=W;c.height=H;const q=c.getContext('2d');q.imageSmoothingEnabled=false;q.drawImage(IM.spring_night,0,0,W,H);const count=(x,y,w,h)=>{const a=g.getImageData(x,y,w,h).data,b=q.getImageData(x,y,w,h).data;let n=0;for(let i=0;i<a.length;i+=4)if(Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2])>8)n++;return n;};return{outside:count(47,136,10,4),wall:count(30,130,8,8),frontHat:(()=>{const a=g.getImageData(48,144,12,16).data;let n=0;for(let i=0;i<a.length;i+=4)if(a[i+2]>a[i]*1.7&&a[i+2]>a[i+1]*.9&&a[i+2]>60)n++;return n;})()};}""")
   outward_pixels=changes['outside'];wall_changed=changes['wall'];front_hat=changes['frontHat'];assert front_hat>8,changes;assert outward_pixels>15 and wall_changed==0,changes
   door_views[4]=Image.open(BytesIO(base64.b64decode(page.evaluate('canvas.toDataURL()').split(',')[1]))).crop((38,118,108,196))
  if name=='changing'and closed_changed is None:
   closed_changed=page.evaluate("""()=>{const c=document.createElement('canvas');c.width=W;c.height=H;const q=c.getContext('2d');q.imageSmoothingEnabled=false;q.drawImage(IM.spring_night,0,0,W,H);const a=g.getImageData(50,125,55,58).data,b=q.getImageData(50,125,55,58).data;let n=0;for(let i=0;i<a.length;i+=4)if(a[i]!==b[i]||a[i+1]!==b[i+1]||a[i+2]!==b[i+2])n++;return n;}""");assert closed_changed==0,closed_changed
  if name=='entering_hut':assert s['doorOpen']==1;inward=inward or s['pete']['x']>80
  if name in ['approach','entering_hut']:walk_keys.add(s['pete']['pose'])
  if name in ['opening_doors','entering_hut','changing']and name not in captured:
   captured.add(name);page.locator('#screen').screenshot(path='/workspace/gratitude-day-sequence/review/night-'+name+'.png')
  if name=='changing':assert s['pete']['hiddenInHut'] and s['doorOpen']==0
  assert s['fade']==0
  brightness_samples.append(page.evaluate("(()=>{let peak=0;for(let y=10;y<H;y+=16)for(let x=10;x<W;x+=16){const a=g.getImageData(x,y,1,1).data;peak=Math.max(peak,a[0],a[1],a[2]);}return peak;})()"))
  if name=='jumping_into_water':jump_samples.append(s['jump'])
  assert time.monotonic()<end,(s,errors);page.wait_for_timeout(20)
 assert all(name in phases for name in ['approach','opening_doors','entering_hut','closing_doors','changing','preparing_jump','jumping_into_water','settling_in_water']),phases
 assert len(door_views)>=3 and 0 in door_views and 4 in door_views and outward_pixels>15 and closed_changed==0,(door_views.keys(),outward_pixels,closed_changed)
 sheet=Image.new('RGB',(70*4*len(door_views),78*4));
 for i,(_,im)in enumerate(sorted(door_views.items())):sheet.paste(im.resize((280,312),Image.Resampling.NEAREST),(i*280,0))
 sheet.save('/workspace/gratitude-day-sequence/review/door-swing-sequence.png')
 assert inward and len(walk_keys)>=3,(inward,walk_keys)
 assert len(jump_samples)>=4 and max(p['height']for p in jump_samples)>15,jump_samples
 assert jump_samples[-1]['x']>jump_samples[0]['x']and min(brightness_samples)>90,(jump_samples,brightness_samples)
 wait('FarmDay.status().springScene.time>10',8);page.locator('#screen').screenshot(path='/workspace/gratitude-day-sequence/review/night-bathing.png');first=page.evaluate('FarmDay.status()');assert first['springScene']['rendering']=='night_background_and_game_sprites'and not first['springScene']['videoPlayback']
 keys=set();positions=set();dog_positions=set();snapshot=page.locator('#screen').screenshot();end=time.monotonic()+6
 while time.monotonic()<end:
  s=page.evaluate('FarmDay.status().springScene');assert s['phase']=='bathing'and s['settled']and s['dog']['waiting'];keys.add(s['pete']['pose']);positions.add(tuple(s['bathPosition']));dog_positions.add((round(s['dog']['x'],3),round(s['dog']['y'],3)));page.wait_for_timeout(100)
 assert keys=={'day_bath1','day_bath2','day_bath7'}and len(positions)==len(dog_positions)==1,(keys,positions,dog_positions)
 assert list(dog_positions)[0]==tuple(spec['springScene']['dogRoute'][-1]),dog_positions
 assert min(((x-79)**2+(y-174)**2)**.5 for x,y in spec['springScene']['dogRoute'])>100
 assert page.locator('#screen').screenshot()!=snapshot
 surface=page.evaluate("""(()=>{const sample=()=>g.getImageData(253,132,30,10).data.slice();FarmSpring.draw();const a=sample();FarmSpring.advance(.8);FarmSpring.draw();const b=sample();let changed=0,total=0;for(let i=0;i<a.length;i+=4){const delta=Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2]);if(delta>8)changed++;total+=delta;}return{changedPixels:changed,totalPixels:a.length/4,meanChannelDifference:total/(a.length/4*3)};})()""");assert surface['changedPixels']==0 and surface['meanChannelDifference']==0,surface
 underwater=page.evaluate("""(()=>{const [x,y]=DATA.springScene.poolPoint,p=g.getImageData(x-3,y+6,6,4).data;let r=0,b=0;for(let i=0;i<p.length;i+=4){r+=p[i];b+=p[i+2];}return{red:r/24,blue:b/24};})()""");assert underwater['blue']>underwater['red'],underwater
 rest=page.evaluate("""(()=>{const activities=new Set(),poses=new Set(),feet=new Set(),events=engine.events.length;for(let i=0;i<900;i++){FarmSpring.advance(.05);FarmSpring.draw();const s=FarmSpring.status();activities.add(s.dog.activity);poses.add(s.dog.pose);feet.add(s.dog.x.toFixed(3)+','+s.dog.y.toFixed(3));}return{activities:[...activities],poses:[...poses],feet:[...feet],silent:engine.events.length===events};})()""");assert all(k in rest['activities']for k in ['idle','lying','belly_up','rolling_over','rising'])and len(rest['feet'])==1 and rest['silent'],rest
 steam=page.evaluate("""(()=>{const c=document.createElement('canvas');c.width=W;c.height=H;const q=c.getContext('2d');q.imageSmoothingEnabled=false;q.drawImage(IM.spring_night,0,0,W,H);const base=q.getImageData(178,65,22,29).data;const measure=()=>{const a=g.getImageData(178,65,22,29).data;let sum=0,y=0;for(let i=0;i<a.length;i+=4){const delta=Math.max(0,(a[i]+a[i+1]+a[i+2]-base[i]-base[i+1]-base[i+2])/3);sum+=delta;y+=delta*Math.floor(i/4/22);}return{weight:sum,y:y/Math.max(1,sum)};};const period=DATA.springScene.steam[0].period,t=FarmSpring.status().time,target=(Math.floor(t/period)+1)*period+period*.55;FarmSpring.advance(target-t);FarmSpring.draw();const first=measure();FarmSpring.advance(.8);FarmSpring.draw();return{first,second:measure()};})()""");assert steam['first']['weight']>100 and steam['second']['y']<steam['first']['y']-1.5,steam
 before=page.evaluate("localStorage.getItem('hmGratitudeFarmJournal.v1')");page.evaluate('FarmSpring.advance(3600*12)');page.wait_for_timeout(100);assert page.evaluate("FarmDay.status().stage==='spring'&&FarmDay.status().springScene.phase==='bathing'");assert page.evaluate("localStorage.getItem('hmGratitudeFarmJournal.v1')")==before;assert page.evaluate("localStorage.getItem('other-program-sentinel')")=='KEEP'
 audio=page.evaluate('OutdoorMockup.status().audioEvents');assert all(audio.count(k)==1 for k in ['door_open','door_close','jump','water_splash']),audio
 assert not errors,errors;browser.close()
report.update(peteCapVisibleInFrontOfLeftDoor=front_hat,fixedDoorHinges=True,doorLeavesKeepFullHeight=True,outwardDoorPixels=outward_pixels,unchangedWallPixelsOutsideSwing=wall_changed,closedDoorBackgroundDifferences=closed_changed,seamlessEntryWithoutBlackout=True,minimumEntryFramePeakBrightness=min(brightness_samples),visibleJumpArcObserved=True,jumpAndSplashCuesPlayOnce=True,dogRestActivities=rest['activities'],dogRestPoses=rest['poses'],dogRestGroundPositionStable=True,dogRestIsSilent=True,risingSteamPixelCentroids=steam,brightPoolAgainstDarkSurroundings=brightness,noRecordedSceneVideo=True,savedBeforeDeparture=True,entryPhases=phases,approvedWalkingPosesObserved=sorted(walk_keys),entersOpenDoorAndDisappearsInside=True,doorsCloseBeforeBathing=True,calmBathingPosesObserved=sorted(keys),fixedBathPosition=list(positions)[0],dogRestsOnRoadBesidePool=list(dog_positions)[0],stillWaterPixelComparison=surface,waterCoversLowerBody=underwater,waterStaysStill=True,steamAnimates=True,stillBathingAfterTwelveSimulatedHours=True,noAnimationStorageWrites=True,doorAndSplashCuesPlayOnce=True,noPageErrors=True)
(repo/'tools/gratitude-farm/NIGHT-SPRING-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
