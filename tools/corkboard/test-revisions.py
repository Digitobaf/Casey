"""Real-pointer gallery, revision behavior and saved-board upgrade checks."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import argparse,atexit,io,json,shutil,subprocess
repo=Path(__file__).resolve().parents[2];parser=argparse.ArgumentParser();parser.add_argument('--report-dir',type=Path,required=True);out=parser.parse_args().report_dir.resolve();out.mkdir(parents=True,exist_ok=True);base='1d156b979b72fbab777d3b2650e050f7a283fd4a'
server=subprocess.Popen(['node',str(repo/'tools/simpom-casey/test-server.mjs'),str(repo)],stdout=subprocess.PIPE,text=True);port=server.stdout.readline().strip();atexit.register(lambda:(server.terminate(),server.wait()))
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1450,'height':1050});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 for ext in ['js','css','json']:
  old=subprocess.check_output(['git','show',base+':assets/apps/corkboard.'+ext],cwd=repo);pg.route('**/assets/apps/corkboard.'+ext,lambda route,request,old=old,ext=ext:route.fulfill(body=old,content_type={'js':'application/javascript','css':'text/css','json':'application/json'}[ext]))
 def opened():
  pg.wait_for_function('!!window.CaseyCorkBoard');pg.locator('#caseyCorkBoardIcon').dblclick();pg.wait_for_function('CaseyCorkBoard.status().loaded&&!CaseyCorkBoard.status().busy')
 def state():return pg.evaluate('CaseyCorkBoard.state()')
 def pt(x,y):
  r=pg.locator('.cb-stage').bounding_box();return r['x']+x*r['width']/1530,r['y']+y*r['height']/1030
 def drag(n,x,y):
  r=n.bounding_box();pg.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2);pg.mouse.down();pg.mouse.move(*pt(x,y),steps=14);pg.mouse.up()
 def node(id):return pg.locator('[data-id="'+id+'"]')
 pg.goto('http://127.0.0.1:'+port);opened();buf=io.BytesIO();Image.new('RGBA',(240,180),(80,120,180,120)).save(buf,format='PNG');pg.locator('#caseyCorkBoard input[type=file]').set_input_files(dict(name='preserved.png',mimeType='image/png',buffer=buf.getvalue()));pg.wait_for_function('CaseyCorkBoard.state().items.length===1&&!CaseyCorkBoard.status().busy');drag(pg.locator('.cb-note-source'),450,400);editor=pg.get_by_role('textbox',name='Post-it text');editor.fill('Keep this existing note');editor.press('Escape');drag(pg.locator('.cb-house'),950,750);pg.evaluate('CaseyCorkBoard.flush()');saved=state();photo=next(v for v in saved['items']if v['kind']=='photo');note=next(v for v in saved['items']if v['kind']=='note');old_pin=next(v for v in saved['items']if v['kind']=='decoration')
 pg.unroute_all();pg.reload();opened();assert state()==saved;assert node(old_pin['id']).locator('canvas').count()==1
 radii=node(note['id']).locator('.cb-content').evaluate('n=>{const s=getComputedStyle(n);return[s.borderTopLeftRadius,s.borderTopRightRadius,s.borderBottomRightRadius,s.borderBottomLeftRadius]}');assert radii==['0px']*4,radii
 node(note['id']).dblclick();assert editor.input_value()=='Keep this existing note';editor.press('Escape')
 palette=pg.locator('.cb-pin-tray');house=pg.locator('.cb-house');house.click();assert palette.is_visible();assert palette.locator('.cb-pin-slot').count()==25;seen=set()
 for row in range(12):
  pg.wait_for_function('[...document.querySelectorAll(".cb-pin-slot canvas")].every(c=>c.width===180)');seen.update(palette.locator('[data-deco-id]').evaluate_all('nodes=>nodes.map(n=>n.dataset.decoId)'))
  if row==9:pg.screenshot(path=str(out/'supplied-tray-new-pins.png'))
  if row<11:pg.get_by_role('button',name='Scroll special pins down',exact=True).click()
 config=pg.evaluate("fetch('/assets/apps/corkboard.json').then(r=>r.json())");assert len(config['decorations'])==76 and seen=={d['id']for d in config['decorations']};assert len([d for d in config['decorations']if d['group']=='Whole candies'])==12
 slider=pg.get_by_role('slider',name='Special pins scrollbar');assert slider.get_attribute('aria-valuenow')=='11';slider.focus();slider.press('Home');assert slider.get_attribute('aria-valuenow')=='0';first=palette.locator('.cb-pin-slot').first;first.focus();first.press('End');assert pg.evaluate('document.activeElement.dataset.index')=='75';pg.keyboard.press('Enter');assert palette.is_hidden();assert state()['items'][-1]['decoId']=='peking-duck-platter'
 house.click();slider.focus();slider.press('Home');r=slider.bounding_box();rail=pg.locator('.cb-picker-rail').bounding_box();pg.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2);pg.mouse.down();pg.mouse.move(r['x']+r['width']/2,rail['y']+rail['height']-3,steps=12);pg.mouse.up();assert slider.get_attribute('aria-valuenow')=='11'
 palette.hover();pg.mouse.wheel(0,-120);pg.wait_for_timeout(100);assert slider.get_attribute('aria-valuenow')=='10';pg.keyboard.press('Escape');assert palette.is_hidden();house.click();pg.mouse.click(*pt(60,900));assert palette.is_hidden()
 house.click();slider.focus();slider.press('Home')
 for i in range(9):pg.get_by_role('button',name='Scroll special pins down',exact=True).click()
 drag(pg.get_by_role('button',name='Pepperoni pizza',exact=True),1000,850);assert palette.is_hidden();pizza=state()['items'][-1];assert pizza['decoId']=='pepperoni-pizza';drag(node(pizza['id']),1370,880);assert not any(v['id']==pizza['id']for v in state()['items'])and palette.is_hidden()
 pg.evaluate("window.__revisionSounds=[];HTMLMediaElement.prototype.play=function(){__revisionSounds.push({src:this.src,loop:this.loop,volume:this.volume});return Promise.resolve()};void 0")
 node(note['id']).click();node(note['id']).focus();pg.keyboard.press('Delete');assert not any(v['id']==note['id']for v in state()['items']);clips=[r for r in pg.evaluate('__revisionSounds')if r['src'].endswith(config['discardSound'])];assert len(clips)==1 and clips[-1]['src'].endswith(config['discardSound'])and not clips[-1]['loop']
 node(photo['id']).click(button='right');pg.get_by_role('menuitem',name='Delete',exact=True).click();pg.wait_for_function('!CaseyCorkBoard.status().busy');assert len([r for r in pg.evaluate('__revisionSounds')if r['src'].endswith(config['discardSound'])])==2;assert pg.evaluate('__revisionSounds.at(-1).src').endswith(config['discardSound'])
 duration=pg.evaluate("async url=>{const ac=new AudioContext();try{return (await ac.decodeAudioData(await(await fetch(url)).arrayBuffer())).duration}finally{await ac.close()}}",config['discardSound']);assert .3<duration<.6
 pg.mouse.click(*pt(20,20),button='right');pg.get_by_role('menuitem',name='Sound on',exact=True).click();count=pg.evaluate('__revisionSounds.length');drag(pg.locator('.cb-note-source'),400,600);editor.fill('Muted discard');editor.press('Escape');n=next(v for v in state()['items']if v['kind']=='note');node(n['id']).click(button='right');pg.get_by_role('menuitem',name='Delete',exact=True).click();assert pg.evaluate('__revisionSounds.length')==count
 pg.evaluate('CaseyCorkBoard.flush()');saved=state();pg.reload();opened();assert state()==saved;assert not errors,errors
 report=dict(oldBoardStatePreservedExactly=True,oldPinDesignRetained=True,allFourNoteCornersSquare=True,nativeNoteEditingRetained=True,suppliedTrayShows25Compartments=True,all76DesignsReachable=True,twelveWholeCandyColors=True,keyboardSelection=True,draggableScrollbar=True,mouseWheelScroll=True,escapeAndOutsideClose=True,dragFromTrayToCork=True,returnToHouseDeletesWithoutOpeningTray=True,discardClipOnceForNoteAndPhoto=True,discardClipNonLooping=True,discardClipDecodes=True,muteRetained=True,exactReloadPersistence=True,pageErrors=errors);(out/'revisions-checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));b.close()
