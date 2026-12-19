from playwright.sync_api import sync_playwright
from pathlib import Path
import shutil,json,subprocess,argparse,atexit
repo=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser();parser.add_argument('--report-dir',type=Path,required=True);args=parser.parse_args();out=args.report_dir.resolve();out.mkdir(parents=True,exist_ok=True)
server=subprocess.Popen(['node',str(repo/'tools/simpom-casey/test-server.mjs'),str(repo)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);port=server.stdout.readline().strip();assert port
atexit.register(lambda:(server.terminate(),server.wait()))
url='http://127.0.0.1:'+port
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox','--autoplay-policy=no-user-gesture-required']);pg=b.new_page(viewport={'width':1450,'height':1050});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto(url);pg.wait_for_function('!!window.CaseyLara');pg.locator('#caseyLaraIcon').dblclick();pg.wait_for_function('CaseyLara.status().opened&&!CaseyLara.status().loading');pg.evaluate("(()=>{const w=document.querySelector('#wp');w.style.display='flex';w.style.left='350px';w.style.top='770px';w.style.width='640px';w.style.height='230px';})()")
 sr=pg.locator('#screen').bounding_box();dims=pg.locator('#screen').evaluate('e=>[e.clientWidth,e.clientHeight]');pg.mouse.dblclick(sr['x']+550*sr['width']/dims[0],sr['y']+771*sr['height']/dims[1]);pg.wait_for_function('CaseyLara.status().target!==null');states=[]
 for i in range(45):
  pg.wait_for_timeout(800);s=pg.evaluate('CaseyLara.status()');states.append(s)
  if s['move']=='idle'and s['support']=='wp':break
 assert s['move']=='idle'and s['support']=='wp'and abs(s['y']-770)<2,s
 assert any(s['move'].startswith('ladder')for s in states);assert any(s['move']=='handstand'for s in states)
 pg.screenshot(path=str(out/'climbed-window.png'));pg.evaluate('CaseyLara.close()');assert pg.locator('#caseyLara').is_hidden();pg.locator('#caseyLaraIcon').dblclick();pg.wait_for_function('CaseyLara.status().opened');assert abs(pg.evaluate('CaseyLara.status().x')-s['x'])<2
 # Pickup stays at frame 15; pistol cues include every firing loop.
 pg.evaluate("window.__laraSoundCalls=[];const original=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){__laraSoundCalls.push({src:this.src,volume:this.volume,frame:CaseyLara.status().frame});return original.call(this);};CaseyLara.perform('pickup')");pg.wait_for_function('CaseyLara.status().move===\"pickup\"');pg.wait_for_function('CaseyLara.status().move===\"idle\"',timeout=10000);calls=pg.evaluate('__laraSoundCalls');assert len(calls)==1 and calls[0]['frame']==15 and calls[0]['volume']==.25,calls
 pg.evaluate("CaseyLara.perform('pistols_draw')");pg.wait_for_function('CaseyLara.status().move===\"pistols_aim\"');pg.evaluate("CaseyLara.perform('pistols_fire')");pg.wait_for_function('CaseyLara.status().move===\"idle\"',timeout=10000);calls=pg.evaluate('__laraSoundCalls');assert [c['frame']for c in calls]==[15,5,0,0,0,8],calls;assert all(c['volume']==.25 for c in calls)
 assert not errors,errors;report=dict(actualDoubleClickWindowEdge=True,approachWallClimbHangAndHandstand=True,standsAtWindowTop=True,closeReopenKeepsPosition=True,manifestSoundsAtLowVolume=True,drawFireHolster=True,pageErrors=errors);Path(str(out/'climb-checks.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report));b.close()
