from pathlib import Path
from playwright.sync_api import sync_playwright
import argparse,subprocess,shutil,json,hashlib
parser=argparse.ArgumentParser();parser.add_argument('--report-dir',type=Path,required=True);parser.add_argument('--approved-preview-root',type=Path);args=parser.parse_args();repo=Path(__file__).resolve().parents[2];approved=args.approved_preview_root;out=args.report_dir.resolve();out.mkdir(parents=True,exist_ok=True);base='26aaae9c2ee400cc998031d03cfdd7d8bc3d9726';servers=[]
def serve(root):
 s=subprocess.Popen(['node',str(repo/'tools/simpom-casey/test-server.mjs'),str(root)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);servers.append(s);port=s.stdout.readline().strip();assert port;return'http://127.0.0.1:'+port
try:
 url=serve(repo);review=serve(approved)if approved else None
 with sync_playwright()as p:
  browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);errors=[]
  def load(url,original=False):
   pg=browser.new_page(viewport={'width':1400,'height':1050},device_scale_factor=2,reduced_motion='reduce');pg.on('pageerror',lambda e:errors.append(str(e)))
   if original:pg.route('**/assets/apps/automaton.js',lambda r:r.fulfill(status=200,content_type='text/javascript',body=subprocess.check_output(['git','show',base+':assets/apps/automaton.js'],cwd=repo)))
   pg.goto(url);pg.locator('#caseyAutomatonIcon').dblclick();pg.wait_for_function('["baseReady","ballReady","tentReady"].every(k=>document.querySelector("#caseyAutomaton").dataset[k]==="true")');pg.evaluate('document.activeElement.blur()');return pg
  page=load(url);preview=load(review)if review else None;old=load(url,True)
  canvas='.automaton-booth-art';render=page.locator(canvas).evaluate('c=>c.toDataURL()');renderHash=hashlib.sha256(render.encode()).hexdigest()
  if preview:
   assert render==preview.locator(canvas).evaluate('c=>c.toDataURL()'),'Rendered assembly differs from approved preview'
   (repo/'tools/automaton-approved-base/approved-render.json').write_text(json.dumps(dict(canvasDataUrlSha256=renderHash,viewport=[1400,1050],deviceScaleFactor=2,reducedMotion=True),indent=2)+'\n')
  else:assert renderHash==json.loads((repo/'tools/automaton-approved-base/approved-render.json').read_text())['canvasDataUrlSha256'],'Rendered assembly differs from approved preview'
  # Everything in the sphere above the pedestal contact region stays byte-identical.
  sphere='''c=>{const s=c.width/1254,x=Math.ceil(495*s),y=Math.ceil(895*s),w=Math.floor(258*s),h=Math.floor(220*s),part=document.createElement('canvas');part.width=w;part.height=h;part.getContext('2d').putImageData(c.getContext('2d').getImageData(x,y,w,h),0,0);return part.toDataURL();}'''
  assert page.locator(canvas).evaluate(sphere)==old.locator(canvas).evaluate(sphere),'Original ball changed above base contact'
  root=page.locator('#caseyAutomaton');root.screenshot(path=str(out/'approved-base-in-widget.png'));r=root.bounding_box();page.screenshot(path=str(out/'approved-base-closeup.png'),clip={'x':r['x']+r['width']*.37,'y':r['y']+r['height']*.71,'width':r['width']*.25,'height':r['height']*.27})
  globe=root.locator('.automaton-globe').bounding_box();hit=root.locator('.automaton-hit').bounding_box();assert globe==hit
  root.locator('.automaton-hit').click();page.wait_for_function('document.querySelector("#caseyAutomaton").dataset.phase==="revealed"',timeout=15000);assert root.locator('.automaton-answer').get_attribute('data-answer');assert not errors,errors
  report=dict(renderedAssemblyMatchesApprovedPreviewExactly=True,canvasDataUrlSha256=renderHash,originalBallPixelsAboveBaseUnchanged=True,ballAndClickAreaStillAligned=True,readingWorks=True,pageErrors=errors);(out/'browser-checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));browser.close()
finally:
 for s in servers:s.terminate();s.wait()
