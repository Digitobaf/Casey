from pathlib import Path
from playwright.sync_api import sync_playwright
import argparse,subprocess,shutil,json,base64
parser=argparse.ArgumentParser();parser.add_argument('--report-dir',type=Path,required=True);args=parser.parse_args();repo=Path(__file__).resolve().parents[2];out=args.report_dir.resolve();out.mkdir(parents=True,exist_ok=True);meta=json.loads((repo/'tools/automaton/media.json').read_text())
server=subprocess.Popen(['node',str(repo/'tools/simpom-casey/test-server.mjs'),str(repo)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);port=server.stdout.readline().strip();assert port
try:
 with sync_playwright()as p:
  browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);page=browser.new_page(viewport={'width':1400,'height':1050},device_scale_factor=2,reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  def open_app(pg):
   pg.goto('http://127.0.0.1:'+port);pg.locator('#caseyAutomatonIcon').dblclick();pg.wait_for_function('["baseReady","ballReady","tentReady"].every(k=>document.querySelector("#caseyAutomaton").dataset[k]==="true")')
  open_app(page);page.evaluate('document.activeElement.blur()');root=page.locator('#caseyAutomaton');root.screenshot(path=str(out/'curved-brass-cradle.png'));r=root.bounding_box();page.screenshot(path=str(out/'cradle-closeup.png'),clip={'x':r['x']+r['width']*.38,'y':r['y']+r['height']*.85,'width':r['width']*.24,'height':r['height']*.1})
  red=page.evaluate('''()=>{const c=document.createElement('canvas');c.width=c.height=1254;const x=c.getContext('2d');x.fillStyle='red';x.fillRect(0,0,1254,1254);return c.toDataURL().split(',')[1];}''')
  probe=browser.new_page(viewport={'width':1400,'height':1050},device_scale_factor=2,reduced_motion='reduce');probe.route('**'+meta['ball'],lambda r:r.fulfill(status=200,content_type='image/png',body=base64.b64decode(red)));open_app(probe)
  contact=probe.locator('.automaton-booth-art').evaluate('''c=>{const a=c.getContext('2d').getImageData(0,0,c.width,c.height).data,s=c.width/1254;let samples=[];for(const dx of [-60,0,60]){const x=Math.round((624+dx)*s);let bottom=0;for(let y=Math.floor(895*s);y<Math.ceil(1153*s);y++){const i=(y*c.width+x)*4;if(a[i]>245&&a[i+1]<10&&a[i+2]<10)bottom=y;}samples.push({dx,bottom,expected:(1019+Math.sqrt(129*129-dx*dx))*s});}const i=(Math.round(1154*s)*c.width+Math.round(624*s))*4,rgb=[a[i],a[i+1],a[i+2]],maximum=Math.max(...rgb);return{samples,brass:rgb,saturation:(maximum-Math.min(...rgb))/maximum};}''')
  assert all(abs(p['bottom']-p['expected'])<2.5 for p in contact['samples']),contact
  assert contact['samples'][1]['bottom']-contact['samples'][0]['bottom']>6,contact
  assert contact['samples'][1]['bottom']-contact['samples'][2]['bottom']>6,contact
  assert contact['brass'][0]>contact['brass'][1]>contact['brass'][2],contact
  assert contact['saturation']<.6 and max(contact['brass'])<185,contact
  root.locator('.automaton-hit').click();page.wait_for_function('document.querySelector("#caseyAutomaton").dataset.phase==="revealed"',timeout=15000);page.evaluate('document.activeElement.blur()');root.screenshot(path=str(out/'curved-cradle-reading.png'))
  assert not errors,errors;report=dict(renderedCurvedContact=contact,readsSuccessfully=True,pageErrors=errors);(out/'browser-checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));browser.close()
finally:server.terminate();server.wait()
