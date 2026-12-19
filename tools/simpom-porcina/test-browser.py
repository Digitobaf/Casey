"""Exercise native composition and real media playback in Casey's iframe."""
from pathlib import Path
from PIL import Image, ImageDraw
import argparse, base64, io, json, shutil, subprocess
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument('--report-dir', type=Path, required=True)
args = parser.parse_args()
repo = Path(__file__).resolve().parents[2]
out = args.report_dir.resolve()
out.mkdir(parents=True, exist_ok=True)
server = subprocess.Popen(['node', str(repo/'tools/simpom-casey/test-server.mjs'), str(repo)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
port = server.stdout.readline().strip()
assert port, server.stderr.read()
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        page = browser.new_page(viewport=dict(width=1400, height=1000))
        errors, failed = [], []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('response', lambda r: failed.append(r.url) if r.status >= 400 and '/assets/apps/simpom/assets/' in r.url else None)
        page.add_init_script('''localStorage.setItem('sims-pomodoro-mockup:v3',JSON.stringify({objectId:'42c078b3',view:1,viewDefaultVersion:2,sound:true,catalogOpen:false,settingsOpen:false,musicEnabled:false}));
        if(window!==window.top){
          window.__testClock=1000;performance.now=()=>window.__testClock;
          window.__sounds=[];const play=HTMLMediaElement.prototype.play;
          HTMLMediaElement.prototype.play=function(){__sounds.push({event:this.dataset.event,loop:this.loop});return play.call(this);};
        }''')
        page.goto('http://127.0.0.1:'+port)
        page.locator('#caseySimPomIcon').dblclick()
        page.wait_for_function('document.querySelector("#caseySimPom").classList.contains("ready")')
        frame = page.locator('#caseySimPom iframe').element_handle().content_frame()
        frame.wait_for_function('!document.querySelector(".sp-live-mode").disabled')
        # Native canvases use the actual shared compositor, not a mock renderer.
        rasters = frame.evaluate('''async()=>{
          const o=SIMS_OBJECTS.find(o=>o.id==='42c078b3'),rule=SIMS_BEHAVIORS[o.id],images=new Map();
          const paths=new Set([...Object.values(o.sprites).flatMap(v=>Object.values(v)),...Object.values(o.layers).flatMap(l=>Object.values(l.views))]);
          await Promise.all([...paths].map(src=>new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>{images.set(src,im);resolve();};im.onerror=reject;im.src=src;})));
          const grid=document.createElement('div');grid.id='porcina-test-grid';grid.style='position:fixed;inset:0;background:#303030;display:grid;grid-template-columns:repeat(6,125px);grid-template-rows:repeat(4,236px);z-index:2147483647;width:750px';document.body.append(grid);
          const result=[];
          for(const v of ['NE','SE','SW','NW'])for(let state=0;state<6;state++){
            const c=SimPomRaster.compose(o,{state,layers:state?[0,state]:[]},v,rule,s=>images.get(s),SIMPOM_MOTION[o.id]);
            const cell=document.createElement('div');cell.style='color:white;font:12px sans-serif';cell.textContent=v+' step '+state;c.style='display:block;image-rendering:pixelated';cell.append(c);grid.append(cell);
            let closedSame=true;if(!state){const b=document.createElement('canvas');b.width=c.width;b.height=c.height;b.getContext('2d').drawImage(images.get(o.sprites[0][v]),0,0);closedSame=b.toDataURL()===c.toDataURL();}
            result.push({view:v,state,closedSame,png:c.toDataURL().split(',')[1]});
          }return result;
        }''')
        frame.locator('#porcina-test-grid').evaluate('e=>e.remove()')
        app = repo/'assets/apps/simpom'
        obj = next(o for o in json.loads((app/'objects.js').read_text().split('=',1)[1].strip().rstrip(';')) if o['id']=='42c078b3')
        ref = json.loads((Path(__file__).parent/'reference-object.json').read_text())
        protected_pixels = visible_pixels = 0
        grid = Image.new('RGB', (750, 944), '#303030')
        labels = ImageDraw.Draw(grid)
        for index, row in enumerate(rasters):
            v, step = row['view'], row['state']
            actual = Image.open(io.BytesIO(base64.b64decode(row['png']))).convert('RGBA')
            x, y = index % 6 * 125, index // 6 * 236
            grid.paste(actual, (x, y+18), actual)
            labels.text((x+4,y+2),f'{v} step {step}',fill='white')
            base = Image.open(app/obj['sprites'][str(step)][v]).convert('RGBA')
            if not step:
                assert row['closedSame']
                continue
            # Independent expectation: the interior is first clipped by the
            # moving native door; shelf food is then laid on its own door.
            opened = Image.open(app/obj['sprites']['5'][v]).convert('RGBA')
            food = Image.open(app/ref['layers']['0']['views'][v]).convert('RGBA')
            shelf = Image.open(app/ref['layers'][str(step)]['views'][v]).convert('RGBA')
            for y in range(base.height):
                for x in range(base.width):
                    if food.getpixel((x,y))[3] and base.getpixel((x,y)) != opened.getpixel((x,y)):
                        food.putpixel((x,y),(0,0,0,0));protected_pixels += 1
                    elif food.getpixel((x,y))[3]:
                        visible_pixels += 1
            expected = base.copy()
            expected.alpha_composite(food)
            expected.alpha_composite(shelf)
            # Chromium premultiplication can round source RGB by one unit.
            for a,b in zip(actual.get_flattened_data(),expected.get_flattened_data()):
                assert abs(a[3]-b[3]) <= 1, (v,step,a,b)
                assert all(abs(a[i]*a[3]-b[i]*b[3])<=512 for i in range(3)), (v,step,a,b)
        grid.save(out/'native-all-views.png')
        frame.locator('.sp-live-mode').click()
        frame.wait_for_function('!!document.querySelector("audio[data-event=fridge_c_running]")&&!document.querySelector("audio[data-event=fridge_c_running]").paused')
        frame.evaluate('''()=>{const a=document.querySelector('audio[data-event=fridge_c_running]');window.__ambient=a;window.__wraps=0;let last=0;a.addEventListener('timeupdate',()=>{if(a.currentTime<last)__wraps++;last=a.currentTime;});}''')
        page.wait_for_timeout(9000)
        loop = frame.evaluate('''()=>({same:__ambient===document.querySelector('audio[data-event=fridge_c_running]'),loop:__ambient.loop,paused:__ambient.paused,wraps:__wraps,duration:__ambient.duration,error:__ambient.error?.code})''')
        assert loop['same'] and loop['loop'] and not loop['paused'] and loop['wraps'] >= 2 and not loop.get('error'), loop
        frame.locator('.sp-sprite-button').click()
        steps = [1,2,3,4,5,4,3,2,1,0]
        durations = [160,160,160,160,1000,100,100,100,100,160]
        for i,step in enumerate(steps):
            frame.wait_for_function('(s)=>+document.querySelector(".sp-canvas").dataset.graphic===s', arg=step)
            assert frame.locator('.sp-canvas').get_attribute('data-layers') == (f'0,{step}' if step else '')
            assert frame.evaluate('__ambient===document.querySelector("audio[data-event=fridge_c_running]")&&!__ambient.paused')
            if step == 5:
                frame.locator('#sims-pomodoro-preview').screenshot(path=str(out/'widget-open.png'))
            # Advance in normal-sized ticks so the player's deliberate
            # background-gap suppression does not skip the close effect.
            left = durations[i]
            while left:
                tick = min(200, left)
                frame.evaluate('(ms)=>__testClock+=ms', tick)
                page.wait_for_timeout(70)
                left -= tick
        assert frame.evaluate('__ambient===document.querySelector("audio[data-event=fridge_c_running]")&&!__ambient.paused')
        sounds = frame.evaluate('__sounds')
        assert sum(s['event']=='fridge_c_running' for s in sounds) == 1, sounds
        assert any(s['event']=='fridge_c_open' and not s['loop'] for s in sounds)
        assert any(s['event']=='fridge_c_close' and not s['loop'] for s in sounds)
        frame.locator('.sp-pause').click()
        assert frame.locator('audio[data-event=fridge_c_running]').count() == 0
        frame.locator('.sp-live-mode').click()
        frame.wait_for_function('!!document.querySelector("audio[data-event=fridge_c_running]")&&!document.querySelector("audio[data-event=fridge_c_running]").paused')
        frame.locator('.sp-buy').click()
        assert frame.locator('audio[data-event=fridge_c_running]').count() == 0
        frame.locator('.sp-live-mode').click()
        frame.wait_for_function('!!document.querySelector("audio[data-event=fridge_c_running]")&&!document.querySelector("audio[data-event=fridge_c_running]").paused')
        frame.locator('.sp-native-reset').click()
        assert frame.locator('audio[data-event=fridge_c_running]').count() == 0
        assert not frame.evaluate('SimPomHost.status().running')
        frame.locator('.sp-sprite-button').click()
        assert frame.locator('audio[data-event=fridge_c_running]').count() == 0
        assert not errors and not failed, (errors,failed)
        report = dict(nativeViewsAndDoorStates=len(rasters), closedPixelsUnchanged=True,
                      originalDoorPixelsProtected=protected_pixels, visibleFoodPixels=visible_pixels,
                      correctForwardAndReverseLayers=True, realAudioLoop=loop,
                      ambientRetainedAcrossWholeClick=True, openCloseEffectsRemainOneShot=True,
                      pauseResetAndBuyStopDrone=True, liveResumesDrone=True,
                      pausedClickDoesNotStartDrone=True, actualCaseyIframe=True, pageErrors=errors, missingMedia=failed)
        (out/'browser-checks.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(report))
        browser.close()
finally:
    server.terminate()
    server.wait()
