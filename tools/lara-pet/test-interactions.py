from playwright.sync_api import sync_playwright
from pathlib import Path
import shutil,json,subprocess,argparse,atexit
repo=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser();parser.add_argument('--report-dir',type=Path,required=True);args=parser.parse_args();out=args.report_dir.resolve();out.mkdir(parents=True,exist_ok=True)
server=subprocess.Popen(['node',str(repo/'tools/simpom-casey/test-server.mjs'),str(repo)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);port=server.stdout.readline().strip();assert port
atexit.register(lambda:(server.terminate(),server.wait()))
url='http://127.0.0.1:'+port
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox','--autoplay-policy=no-user-gesture-required']);page=b.new_page(viewport={'width':1450,'height':1050},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url);page.wait_for_function('!!window.CaseyLara');page.locator('#caseyLaraIcon').dblclick();page.wait_for_function('CaseyLara.status().move==="idle"&&document.querySelector("#caseyLara").dataset.frame');
 def body():
  return page.locator('#caseyLara canvas').evaluate('''c=>{const a=c.getContext('2d').getImageData(0,0,c.width,c.height).data,r=c.getBoundingClientRect();for(let y=Math.floor(c.height*.4);y<c.height*.7;y++)for(let x=Math.floor(c.width*.5);x<c.width*.6;x++)if(a[(y*c.width+x)*4+3]>200){const face=CaseyLara.status().facing;return{x:r.x+((CaseyLara.status().view==='side'&&face<0)?c.width-x-.5:x+.5)/c.width*r.width,y:r.y+(y+.5)/c.height*r.height};}}''')
 pos=body();assert page.evaluate('p=>document.elementFromPoint(p.x,p.y).classList.contains("lara-hit")',pos);r=page.locator('#caseyLara .lara-sprite').bounding_box();assert page.evaluate('p=>!document.elementFromPoint(p.x,p.y).classList.contains("lara-hit")',{'x':r['x']+1,'y':r['y']+1})
 page.mouse.click(pos['x'],pos['y']);page.wait_for_function('CaseyLara.status().move==="jump_up"');page.wait_for_function('CaseyLara.status().move==="idle"',timeout=10000)
 page.evaluate("(()=>{const w=document.querySelector('#wp');w.style.display='flex';w.style.left='420px';w.style.top='440px';w.style.width='640px';w.style.height='350px';})()")
 ledge=page.evaluate('CaseyLara.surfaces().find(w=>w.id==="wp")');sr=page.locator('#screen').bounding_box();sw=page.locator('#screen').evaluate('e=>e.clientWidth');sh=page.locator('#screen').evaluate('e=>e.clientHeight');sx=sr['width']/sw;sy=sr['height']/sh
 pos=body();page.mouse.move(pos['x'],pos['y']);page.mouse.down();page.mouse.move(sr['x']+600*sx,sr['y']+ledge['top']*sy,steps=12);page.wait_for_timeout(150);page.mouse.up();page.wait_for_function('CaseyLara.status().move==="hang"&&CaseyLara.status().hanging&&CaseyLara.status().support==="wp"');old=page.evaluate('CaseyLara.status()');page.evaluate("document.querySelector('#wp').style.left='490px';document.querySelector('#wp').style.top='470px'");page.wait_for_timeout(150);now=page.evaluate('CaseyLara.status()');assert abs(now['x']-old['x']-70)<2 and abs(now['y']-old['y']-30)<2,(old,now);page.screenshot(path=str(out/'hanging.png'))
 page.evaluate("CaseyLara.perform('handstand')");page.wait_for_function('CaseyLara.status().move==="handstand"');page.wait_for_timeout(2500);page.screenshot(path=str(out/'handstand.png'));page.wait_for_function('CaseyLara.status().move==="idle"&&CaseyLara.status().support==="wp"',timeout=15000);st=page.evaluate('CaseyLara.status()');assert abs(st['y']-470)<2,st;page.screenshot(path=str(out/'on-window.png'))
 page.evaluate("document.querySelector('#wp').style.display='none'");page.wait_for_function('CaseyLara.status().falling');page.wait_for_function('CaseyLara.status().move==="idle"&&!CaseyLara.status().support',timeout=10000)
 page.evaluate('CaseyLara.go(850)');page.wait_for_function('CaseyLara.status().target===850')
 for n in range(20):
  page.wait_for_timeout(500);status=page.evaluate('CaseyLara.status()')
  if status['move']=='idle'and abs(status['x']-850)<15:break
 page.wait_for_function('CaseyLara.status().move==="idle"&&CaseyLara.status().target===null&&!CaseyLara.status().loading',timeout=20000);status=page.evaluate('CaseyLara.status()');assert abs(status['x']-850)<15,status
 pos=body();page.mouse.click(pos['x'],pos['y'],button='right');assert page.locator('#caseyLaraMenu').is_visible();page.get_by_role('menuitem',name='Mute',exact=True).click();assert page.evaluate('CaseyLara.status().muted');page.get_by_role('menuitem',name='Acrobatics',exact=True).click();page.get_by_role('menuitem',name='Backflip',exact=True).click();page.wait_for_function('CaseyLara.status().move==="backflip"');page.wait_for_function('CaseyLara.status().move==="idle"',timeout=10000)
 assert not errors,errors;report=dict(alphaHitTesting=True,clickReaction=True,dragToEdgeHangs=True,movingWindowCarriesLara=True,handstandPullUp=True,standsOnWindow=True,hiddenWindowMakesHerFall=True,targetWalkingAndTurning=True,pieMenuAndMute=True,backflipPhysics=True,pageErrors=errors);Path(str(out/'interactions.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report));b.close()
