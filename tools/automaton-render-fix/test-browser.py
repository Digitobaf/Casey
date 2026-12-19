from pathlib import Path
from playwright.sync_api import sync_playwright
import argparse,subprocess,shutil,json,base64

parser=argparse.ArgumentParser();parser.add_argument('--report-dir',type=Path,required=True);args=parser.parse_args();repo=Path(__file__).resolve().parents[2];out=args.report_dir.resolve();out.mkdir(parents=True,exist_ok=True)
media=json.loads((repo/'tools/automaton/media.json').read_text());base='c0c0bd05c0b9d45914f5e2d1c0e5d521c37c705b'
oldJS=subprocess.check_output(['git','show',base+':assets/apps/automaton.js'],cwd=repo,text=True);oldCSS=subprocess.check_output(['git','show',base+':assets/apps/automaton.css'],cwd=repo,text=True)
server=subprocess.Popen(['node',str(repo/'tools/simpom-casey/test-server.mjs'),str(repo)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);port=server.stdout.readline().strip();assert port,server.stderr.read()
try:
 with sync_playwright()as p:
  browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);errors=[]
  def open_app(old=False,synthetic=None):
   page=browser.new_page(viewport={'width':1400,'height':1050},device_scale_factor=1,reduced_motion='reduce');page.on('pageerror',lambda e:errors.append(str(e)))
   page.add_init_script("window.__coinPlays=[];const originalPlay=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){if(this.dataset.event==='automaton_coin_drop')window.__coinPlays.push({src:this.src,when:performance.now()});return originalPlay.call(this);};")
   if old:
    page.route('**/assets/apps/automaton.js*',lambda r:r.fulfill(status=200,content_type='text/javascript',body=oldJS));page.route('**/assets/apps/automaton.css*',lambda r:r.fulfill(status=200,content_type='text/css',body=oldCSS))
   if synthetic is not None:page.route('**'+media['tent'],lambda r:r.fulfill(status=200,content_type='image/png',body=synthetic))
   page.goto('http://127.0.0.1:'+port);page.locator('#caseyAutomatonIcon').dblclick();page.wait_for_function('document.querySelector("#caseyAutomaton").dataset.tentReady==="true"');page.evaluate('document.activeElement.blur()');return page
  def compare_roof(page):
   return page.evaluate('''async url=>{
    const src=new Image();src.src=url;await src.decode();const matte=document.createElement('canvas');matte.width=src.naturalWidth;matte.height=src.naturalHeight;const m=matte.getContext('2d',{willReadFrequently:true});m.drawImage(src,0,0);const data=m.getImageData(0,0,matte.width,matte.height);
    for(let i=0;i<data.data.length;i+=4){const v=Math.max(data.data[i],data.data[i+1],data.data[i+2]);data.data[i+3]=Math.round(data.data[i+3]*Math.min(255,Math.max(0,(v-3)*17))/255);}m.putImageData(data,0,0);
    const actual=document.querySelector('#caseyAutomaton .automaton-booth-art'),expected=document.createElement('canvas');expected.width=actual.width;expected.height=actual.height;expected.getContext('2d').drawImage(matte,0,0,expected.width,expected.height);
    const height=Math.floor(actual.height*.38),a=actual.getContext('2d').getImageData(0,0,actual.width,height).data,e=expected.getContext('2d').getImageData(0,0,expected.width,height).data;let wrong=0,maxError=0;
    for(let i=0;i<a.length;i+=4){let error=0;for(let j=0;j<4;j++)error=Math.max(error,Math.abs(a[i+j]-e[i+j]));if(error>2)wrong++;maxError=Math.max(maxError,error);}
    return{sourceWidth:src.naturalWidth,sourceHeight:src.naturalHeight,pixels:a.length/4,wrongPixels:wrong,maxError,imageRendering:getComputedStyle(actual).imageRendering};
   }''',media['tent'])
  before=open_app(old=True);broken=compare_roof(before);assert broken['wrongPixels']>broken['pixels']*.05,broken;before.locator('#caseyAutomaton').screenshot(path=str(out/'before.png'));before.close()
  fixed=open_app();corrected=compare_roof(fixed);assert corrected['sourceWidth']==1254 and corrected['sourceHeight']==1254;assert corrected['wrongPixels']==0,corrected;assert corrected['imageRendering']=='auto';fixed.locator('#caseyAutomaton').screenshot(path=str(out/'after.png'))
  assert fixed.locator('#caseyAutomatonIcon img').get_attribute('src')==media['icon'];assert fixed.locator('#caseyAutomatonTask img').get_attribute('src')==media['icon'];fixed.locator('#caseyAutomatonIcon').screenshot(path=str(out/'coin-icon.png'))
  fixed.emulate_media(reduced_motion='no-preference');root=fixed.locator('#caseyAutomaton');coin=root.locator('.automaton-coin');c=coin.bounding_box();fixed.mouse.move(c['x']+c['width']/2,c['y']+c['height']/2);fixed.mouse.down();fixed.mouse.move(c['x']-100,c['y']-90,steps=5);fixed.mouse.up();assert fixed.evaluate('__coinPlays.length')==0;assert root.get_attribute('data-phase')=='idle'
  c=coin.bounding_box();r=root.bounding_box();fixed.mouse.move(c['x']+c['width']/2,c['y']+c['height']/2);fixed.mouse.down();fixed.mouse.move(r['x']+r['width']*.4984,r['y']+r['height']*.752,steps=8);started=fixed.evaluate('performance.now()');fixed.mouse.up();fixed.wait_for_function('__coinPlays.length===1');played=fixed.evaluate('__coinPlays[0]');delay=played['when']-started;assert 150<=delay<=600,delay
  fixed.wait_for_function('document.querySelector("audio[data-event=automaton_coin_drop]")?.currentTime>0');audio=fixed.locator('audio[data-event=automaton_coin_drop]');a=audio.evaluate('a=>({loop:a.loop,paused:a.paused,error:a.error?.code,duration:a.duration,src:a.currentSrc})');assert not a['loop']and not a['paused']and not a['error']and a['src'].endswith(media['coin_sound'])and 1.2<a['duration']<1.5,a
  fixed.wait_for_timeout(450);assert fixed.evaluate('__coinPlays.length')==1
  def menu(action):
   r=root.bounding_box();fixed.mouse.click(r['x']+r['width']*.8,r['y']+r['height']*.59,button='right');root.get_by_role('menuitem',name=action,exact=True).click()
  menu('Minimize');assert audio.evaluate('a=>a.paused');fixed.locator('#caseyAutomatonTask').click();assert fixed.evaluate('__coinPlays.length')==1;menu('Close');fixed.locator('#caseyAutomatonIcon').dblclick();fixed.emulate_media(reduced_motion='reduce');coin.focus();fixed.keyboard.press('Enter');fixed.wait_for_function('__coinPlays.length===2');fixed.wait_for_timeout(150);assert fixed.evaluate('__coinPlays.length')==2;fixed.close()
  # A semi-transparent colored fixture must remain semi-transparent after keying.
  fixture=browser.new_page();data=fixture.evaluate('''()=>{const c=document.createElement('canvas');c.width=c.height=8;const x=c.getContext('2d'),d=x.createImageData(8,8);for(let i=0;i<d.data.length;i+=4){d.data[i]=200;d.data[i+1]=80;d.data[i+2]=130;d.data[i+3]=64;}x.putImageData(d,0,0);return c.toDataURL().split(',')[1];}''');fixture.close()
  transparent=open_app(synthetic=base64.b64decode(data));alpha=transparent.locator('.automaton-booth-art').evaluate('c=>c.getContext("2d").getImageData(Math.floor(c.width/2),Math.floor(c.height*.1),1,1).data[3]');assert alpha==64,alpha;transparent.close();assert not errors,errors
  report=dict(originalBugReproduced=True,before=broken,after=corrected,fullResolutionRoofMatchesOriginalArtwork=True,existingAlpha64Remains64=alpha,scopedSmoothRendering=True,desktopAndTaskbarUseCoinIcon=True,missedDropMakesNoSound=True,clinkPlaysExactlyOnceAtInsertion=True,clinkDelayMs=round(delay),originalUploadedMp3PlaysWithoutMediaError=a,minimizeStopsClinkAndRestoreDoesNotReplay=True,reducedMotionKeyboardDropPlaysOnce=True,pageErrors=errors);(out/'browser-checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));browser.close()
finally:server.terminate();server.wait()
