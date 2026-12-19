from pathlib import Path
from playwright.sync_api import sync_playwright
import argparse,subprocess,json,shutil

parser=argparse.ArgumentParser();parser.add_argument('--report-dir',type=Path,required=True);args=parser.parse_args();repo=Path(__file__).resolve().parents[2];out=args.report_dir.resolve();out.mkdir(parents=True,exist_ok=True)
server=subprocess.Popen(['node',str(repo/'tools/simpom-casey/test-server.mjs'),str(repo)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);port=server.stdout.readline().strip();assert port,server.stderr.read()
try:
 with sync_playwright()as p:
  browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);page=browser.new_page(viewport={'width':1600,'height':1100});errors=[];missing=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('response',lambda r:missing.append(r.url)if r.status>=400 and'/assets/'in r.url else None)
  page.add_init_script("localStorage.setItem('caseysRoomAutomaton:v1',JSON.stringify({x:.08,y:.25}));localStorage.setItem('caseysRoomCrystalBall:v1',JSON.stringify({x:.88,y:.25}));")
  page.goto('http://127.0.0.1:'+port);page.locator('#caseyAutomatonIcon').dblclick();auto=page.locator('#caseyAutomaton');crystal=page.locator('#caseyCrystalBall');page.wait_for_function('document.querySelector("#caseyAutomaton").dataset.tentReady==="true"');assert auto.is_visible()and crystal.is_hidden();assert page.locator('#caseyAutomatonIcon span').inner_text()=='Automaton';assert auto.get_attribute('aria-label')=='Automaton'
  icon=page.locator('#caseyAutomatonIcon img').bounding_box();oldIcon=page.locator('#caseyCrystalIcon img').bounding_box();assert abs(icon['width']-oldIcon['width'])<1 and abs(icon['height']-oldIcon['height'])<1
  page.locator('#caseyCrystalIcon').dblclick();assert crystal.is_visible()and auto.is_visible();assert crystal.locator('.crystal-controls').is_visible();assert auto.locator('.automaton-controls').is_hidden();assert page.locator('#caseyCrystalTask').inner_text().strip()=='Crystal Ball';assert page.locator('#caseyAutomatonTask').inner_text().strip()=='Automaton'
  page.locator('#startB').click();assert page.locator('[data-automaton-menu]').inner_text().strip()=='Automaton';assert page.locator('[data-crystal-menu]').inner_text().strip()=='Crystal Ball';page.locator('#startB').click()
  poses=set();spins=set()
  for i in range(30):poses.add(auto.get_attribute('data-head-frame'));spins.add(auto.get_attribute('data-coin-frame'));page.wait_for_timeout(170)
  assert len(poses)>1 and len(spins)>1;assert crystal.get_attribute('data-phase')=='idle'
  # Only Automaton consumes the coin; Crystal Ball remains idle until asked.
  coin=auto.locator('.automaton-coin');c=coin.bounding_box();r=auto.bounding_box();page.mouse.move(c['x']+c['width']/2,c['y']+c['height']/2);page.mouse.down();held=auto.get_attribute('data-coin-frame');page.wait_for_timeout(170);assert auto.get_attribute('data-coin-frame')==held;page.mouse.move(r['x']+r['width']*.4984,r['y']+r['height']*.752,steps=8);page.mouse.up();page.wait_for_function('document.querySelector("#caseyAutomaton").dataset.phase==="thinking"');assert crystal.get_attribute('data-phase')=='idle'
  crystal.locator('.crystal-hit').click();page.wait_for_function('["#caseyAutomaton","#caseyCrystalBall"].every(s=>document.querySelector(s).dataset.phase==="writing")',timeout=15000)
  masks=page.locator('#caseyAutomaton mask,#caseyCrystalBall mask').evaluate_all('(es)=>es.map(e=>e.id)');assert masks and len(masks)==len(set(masks));assert any(s.startswith('automaton-ink-')for s in masks)and any(s.startswith('crystal-ink-')for s in masks)
  page.wait_for_function('["#caseyAutomaton","#caseyCrystalBall"].every(s=>document.querySelector(s).dataset.phase==="revealed")',timeout=10000);assert auto.locator('.automaton-answer').get_attribute('data-answer')and crystal.locator('.crystal-answer').get_attribute('data-answer')
  # Check every authored layout against the actual inset region in Automaton.
  fit=page.evaluate('''async()=>{
   const bytes=await CaseyAssets.arrayBuffer('/assets/data/5f17fc239faddaf4a809aacb.gz'),stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip')),library=JSON.parse(await new Response(stream).text()),root=document.querySelector('#caseyAutomaton'),globe=root.querySelector('.automaton-globe').getBoundingClientRect(),host=root.querySelector('.automaton-answer'),box=host.getBoundingClientRect(),ns='http://www.w3.org/2000/svg';let minimum=1;
   const svg=document.createElementNS(ns,'svg');svg.style='position:absolute;visibility:hidden';host.append(svg);
   for(const art of library){svg.replaceChildren();for(const data of [...art.g,...art.o]){const path=document.createElementNS(ns,'path');path.setAttribute('d',data.d);svg.append(path);const b=path.getBBox(),pad=(data.w||.08)/2;for(const x of[b.x-pad,b.x+b.width+pad])for(const y of[b.y-pad,b.y+b.height+pad]){const dx=box.x+x*box.width/320-globe.x-globe.width/2,dy=box.y+y*box.width/320-globe.y-globe.height/2;minimum=Math.min(minimum,1-Math.hypot(dx,dy)/(globe.width/2));}}}svg.remove();return{count:library.length,minimumRadialMargin:minimum};
  }''');assert fit['count']==20 and fit['minimumRadialMargin']>=.28,fit
  page.evaluate('document.activeElement.blur()');page.screenshot(path=str(out/'automaton-and-crystal-ball.png'))
  # The right-click menu affects only Automaton; its original sibling stays open.
  def menu():
   r=auto.bounding_box();page.mouse.click(r['x']+r['width']*.8,r['y']+r['height']*.59,button='right');assert auto.locator('.automaton-context-menu').is_visible()
  menu();auto.get_by_role('menuitem',name='Minimize',exact=True).click();assert auto.is_hidden()and crystal.is_visible();frozen=auto.get_attribute('data-coin-frame');page.wait_for_timeout(250);assert auto.get_attribute('data-coin-frame')==frozen;page.locator('#caseyAutomatonTask').click();assert auto.is_visible()
  oldSaved=page.evaluate('localStorage.getItem("caseysRoomCrystalBall:v1")');r=auto.bounding_box();page.mouse.move(r['x']+r['width']*.51,r['y']+r['height']*.18);page.mouse.down();page.mouse.move(r['x']+r['width']*.51+45,r['y']+r['height']*.18+12,steps=5);page.mouse.up();assert page.evaluate('localStorage.getItem("caseysRoomCrystalBall:v1")')==oldSaved;assert json.loads(page.evaluate('localStorage.getItem("caseysRoomAutomaton:v1")'))['x']!=.08
  menu();auto.get_by_role('menuitem',name='Close',exact=True).click();assert auto.is_hidden()and crystal.is_visible();assert page.locator('#caseyAutomatonTask').is_hidden()and page.locator('#caseyCrystalTask').is_visible()
  page.emulate_media(reduced_motion='reduce');page.locator('#caseyAutomatonIcon').dblclick();page.wait_for_timeout(150);assert auto.get_attribute('data-head-frame')=='0'and auto.get_attribute('data-coin-frame')=='0'
  auto.locator('.automaton-coin').focus();page.keyboard.press('Enter');page.wait_for_function('document.querySelector("#caseyAutomaton").dataset.phase==="revealed"',timeout=10000)
  alpha=auto.locator('.automaton-booth-art').evaluate('c=>{const a=c.getContext("2d").getImageData(0,0,c.width,c.height).data;return[a[3],a[(c.width-1)*4+3],a[(c.width*c.height-1)*4+3]]}');assert alpha==[0,0,0]
  page.set_viewport_size({'width':850,'height':800});page.wait_for_timeout(150);r=auto.bounding_box();s=page.locator('#screen').bounding_box();assert r['width']<=s['width']and r['height']<=s['height']-31
  assert not errors and not missing,(errors,missing)
  report=dict(bothProgramsOpenTogether=True,distinctIconsAndStartEntries=True,iconSizeMatchesDesktop=True,independentReadingsAndSvgMaskIds=True,crystalControlsAndAppearanceRetained=True,independentPositionStorage=True,rightClickOnlyAutomatonControls=True,randomSilentIdlePoses=sorted(poses),spinningCoinStopsWhenHeld=True,slotDropAndKeyboardCoinWork=True,allAnswerLayoutsInset=fit,minimizedAnimationPauses=True,reducedMotionUsesStillPoses=True,transparentCanvasCorners=alpha,responsiveFitsScreen=True,pageErrors=errors,missingAssets=missing)
  (out/'browser-checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));browser.close()
finally:server.terminate();server.wait()
