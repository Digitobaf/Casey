"""Regress the pre-Natsume flash with a deliberately stale poster and slow audio."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import shutil,time,json
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);page=b.new_page(viewport={'width':1000,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://127.0.0.1:3000/',timeout=90000);end=time.monotonic()+100
 while not page.evaluate('window.FarmDay?.status().ready'):
  assert time.monotonic()<end,errors;page.wait_for_timeout(50)
 page.evaluate("""(()=>{video.currentTime=20;video.hidden=false;video.classList.add('visible');const original=engine.title;engine.title=async function(...args){await new Promise(r=>setTimeout(r,2000));return original.apply(this,args);};window.flashViolations=[];const audit=()=>{const s=FarmStartup.status(),v=getComputedStyle(video),cover=getComputedStyle(document.querySelector('#title-controls')).backgroundColor;if(s.bootCompleted&&!s.openingFrameReady&&v.visibility==='visible'&&cover!=='rgb(0, 0, 0)')flashViolations.push({s,cover,time:video.currentTime});requestAnimationFrame(audit);};requestAnimationFrame(audit);})()""")
 end=time.monotonic()+30
 while page.evaluate('FarmStartup.status().mode')!='waiting':
  assert time.monotonic()<end,(errors,page.evaluate('FarmStartup.status()'));page.wait_for_timeout(40)
 page.wait_for_timeout(250);page.locator('.display').screenshot(path='/workspace/gratitude-day-sequence/review/flash-delay-covered.png');im=Image.open('/workspace/gratitude-day-sequence/review/flash-delay-covered.png').convert('RGB');assert all(hi==0 for lo,hi in im.crop((2,2,im.width-2,im.height-2)).getextrema()),im.getextrema()
 while not page.evaluate('FarmStartup.status().openingFrameReady'):
  assert time.monotonic()<end,(errors,page.evaluate('FarmStartup.status()'));page.wait_for_timeout(25)
 opening=page.evaluate('FarmStartup.status()');print('revealed',opening,flush=True);assert page.evaluate('FarmStartup.status().openingFrameTime<1');assert page.evaluate('video.currentTime')<2
 while page.evaluate('video.currentTime')<1.6:page.wait_for_timeout(30)
 page.locator('.display').screenshot(path='/workspace/gratitude-day-sequence/review/flash-fixed-natsume.png');assert not page.evaluate('flashViolations');assert not errors,errors;report={'staleTitlePosterAt20SecondsForced':True,'audioDecodeDelayedByMilliseconds':2000,'transitionScreenshotInteriorEntirelyBlack':True,'firstPresentedOpeningFrame':opening['openingFrameTime'],'noVisiblePosterBeforeNatsume':not page.evaluate('flashViolations'),'noPageErrors':not errors};b.close()
 (Path(__file__).resolve().parents[2]/'tools/gratitude-farm/STARTUP-TRANSITION-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
