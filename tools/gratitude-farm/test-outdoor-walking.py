"""Owner-media browser check: complete PNG walking, four headings and reachable animals."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil,time,base64
root=Path('/workspace/gratitude-outdoor-mockup');html=(root/'Gratitude-Farm-Outdoor-Mockup.html').read_text();out=root/'four-walk-checks';out.mkdir(exist_ok=True)
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':1000,'height':900},offline=True);ctx.route('https://gf.test/**',lambda r:r.fulfill(body=html,content_type='text/html'));pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto('https://gf.test/',timeout=60000)
 end=time.monotonic()+60
 while not pg.evaluate('window.OutdoorMockup?.status().nativeWalkingReady&&OutdoorMockup.status().hasDog&&OutdoorMockup.status().recordedBrushReady'):
  assert time.monotonic()<end,(errors,pg.evaluate('OutdoorMockup.status()'));pg.wait_for_timeout(70)
 pg.evaluate('OutdoorMockup.enterFarm()');pg.locator('canvas').focus();results=[]
 for arrow,x,y,heading in [('ArrowDown',181,150,'SE'),('ArrowUp',257,188,'NW'),('ArrowRight',190,188,'NE'),('ArrowLeft',270,148,'SW')]:
  pg.evaluate('([x,y])=>{care=null;route=[];pendingAnimal=null;keys.clear();farmer.x=x;farmer.y=y;farmer.distance=0;}',[x,y]);assert pg.evaluate('OutdoorMockup.allowed(farmer.x,farmer.y)'),(arrow,x,y)
  pg.keyboard.down(arrow);phases=set();t=time.monotonic()+.88
  while time.monotonic()<t:
   st=pg.evaluate('OutdoorMockup.status()');phases.add(st['farmer']['frame']);pg.wait_for_timeout(15)
  pg.keyboard.up(arrow);st=pg.evaluate('OutdoorMockup.status()');print(arrow,st['farmer'],sorted(phases),flush=True);assert st['farmer']['facing']==heading;assert phases==set(range(8)),(arrow,phases)
  pg.locator('canvas').screenshot(path=str(out/(heading+'.png')));results.append({'key':arrow,'heading':heading,'phases':sorted(phases)})
 # Routes contain only the four isometric headings and all old animal approaches work.
 for animal in ['cow','sheep','hen','hen2','dog','horse']:
  pg.evaluate('(id)=>OutdoorMockup.visitAnimal(id)',animal);r=pg.evaluate('route');print(animal,'route',len(r),r,flush=True);assert r,animal
  assert pg.evaluate('''(()=>{let last=farmer;for(const p of route){if(Math.abs(Math.abs(p.x-last.x)-2*Math.abs(p.y-last.y))>.001)return false;last=p;}return true;})()''')
  end=time.monotonic()+12
  while time.monotonic()<end:
   st=pg.evaluate('OutdoorMockup.status()');assert pg.evaluate('OutdoorMockup.allowed(farmer.x,farmer.y)')
   if not st['route']and not st['farmer']['moving']and not st['care']:break
   pg.wait_for_timeout(30)
  else:raise AssertionError(('stuck',animal,st))
 assert not errors,errors
 for heading in ['SW','SE','NW','NE']:
  for frame in range(8):
   data=pg.evaluate('''([heading,frame])=>{care=null;route=[];farmer.x=192;farmer.y=160;farmer.facing=heading;farmer.flip=heading.endsWith('E');farmer.moving=true;farmer.distance=(frame+.1)*DATA.motion.pixelsPerPose;g.fillStyle='#a99470';g.fillRect(0,0,W,H);drawFarmer();return canvas.toDataURL();}''',[heading,frame]);(out/f'{heading}{frame}.png').write_bytes(base64.b64decode(data.split(',')[1]))
 (out/'initial-results.json').write_text(json.dumps({'allFour':results,'allAnimalsReachable':True,'errors':errors},indent=2));b.close()
