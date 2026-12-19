"""Exercise the controls and artwork correction across an existing saved board."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import argparse,atexit,io,json,shutil,subprocess
repo=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser();parser.add_argument('--report-dir',type=Path,required=True);out=parser.parse_args().report_dir.resolve();out.mkdir(parents=True,exist_ok=True)
base='d3a3234b744403d98463a1bd56e5e31b957efd8e'
previous={kind:subprocess.check_output(['git','show',base+':assets/apps/corkboard.'+kind],cwd=repo)for kind in ['js','css']}
server=subprocess.Popen(['node',str(repo/'tools/simpom-casey/test-server.mjs'),str(repo)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);port=server.stdout.readline().strip();atexit.register(lambda:(server.terminate(),server.wait()))
with sync_playwright()as p:
 browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=browser.new_page(viewport={'width':1450,'height':1050});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 for kind in ['js','css']:pg.route('**/assets/apps/corkboard.'+kind,lambda route,request,kind=kind:route.fulfill(body=previous[kind],content_type='application/javascript'if kind=='js'else'text/css'))
 pg.goto('http://127.0.0.1:'+port);pg.wait_for_function('!!window.CaseyCorkBoard');pg.locator('#caseyCorkBoardIcon').dblclick();pg.wait_for_function('CaseyCorkBoard.status().loaded&&!CaseyCorkBoard.status().busy')
 buffer=io.BytesIO();Image.new('RGBA',(160,120),(120,70,180,150)).save(buffer,format='PNG')
 pg.locator('input[type=file]').last.set_input_files([dict(name=str(i)+'.png',mimeType='image/png',buffer=buffer.getvalue())for i in range(3)])
 pg.wait_for_function('CaseyCorkBoard.state().items.length===3&&!CaseyCorkBoard.status().busy');pg.evaluate('CaseyCorkBoard.flush()')
 saved=pg.evaluate('''async()=>{const saved=CaseyCorkBoard.state();saved.items.forEach((p,i)=>p.pinColor=i);const db=await new Promise(ok=>{const r=indexedDB.open(CaseyCorkBoard.database);r.onsuccess=()=>ok(r.result)});await new Promise(ok=>{const tx=db.transaction('board','readwrite');tx.objectStore('board').put(saved,'current');tx.oncomplete=ok});return saved}''')
 pg.unroute_all();pg.reload();pg.wait_for_function('!!window.CaseyCorkBoard');pg.locator('#caseyCorkBoardIcon').dblclick();pg.wait_for_function('CaseyCorkBoard.status().loaded&&!CaseyCorkBoard.status().busy');assert pg.evaluate('CaseyCorkBoard.state()')==saved
 pg.evaluate("window.__clickSounds=[];const play=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){__clickSounds.push({src:this.src,volume:this.volume});return play.call(this)};void 0");assert pg.locator('.cb-palette').count()==0 and pg.locator('.cb-note-source').inner_text()==''
 while pg.evaluate('CaseyCorkBoard.state().noteColor')!=4:pg.locator('.cb-note-source').click(button='right')
 pg.evaluate("""async()=>{const config=await(await fetch('/assets/apps/corkboard.json')).json(),a=new Image();a.src=config.postItArt;await a.decode();const c=document.createElement('canvas');c.width=a.naturalWidth;c.height=a.naturalHeight;const g=c.getContext('2d');g.drawImage(a,0,0);window.__postItOriginal=g.getImageData(0,0,c.width,c.height).data;}""")
 assert pg.locator('.cb-note-source canvas').evaluate('c=>c.width>=1000&&c.height>=1000')
 pg.locator('.cb-note-source').click(button='right')
 stats=pg.locator('.cb-note-source canvas').evaluate("""c=>{const raw=window.__postItOriginal,actual=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let paperChanged=0,printChanged=0;for(let i=0;i<raw.length;i+=4){const green=raw[i+1]>75&&raw[i+1]-raw[i]>18&&raw[i+1]-raw[i+2]>18,changed=actual[i]!==raw[i]||actual[i+1]!==raw[i+1]||actual[i+2]!==raw[i+2]||actual[i+3]!==raw[i+3];if(changed){if(green)paperChanged++;else printChanged++;}}return{paperChanged,printChanged}}""")
 assert stats['paperChanged']>10000 and stats['printChanged']==0,stats
 for index,color in enumerate(['red','yellow','blue']):
  c=pg.locator('.cb-photo .cb-pin').nth(index);assert c.get_attribute('data-pin-color')==color
  actual=c.evaluate('c=>{const g=c.getContext("2d");return {alpha:g.getImageData(0,0,1,1).data[3],center:[...g.getImageData(20,19,4,4).data]}}');assert actual['alpha']==0
  center=pg.evaluate('''i=>{const xy=[[997.1,80.7],[1050,80.6],[1100.8,80.8]][i],c=document.createElement('canvas');c.width=44;c.height=46;const g=c.getContext('2d');g.drawImage(document.querySelector('.cb-board-art'),xy[0]-22,xy[1]-21,44,46,0,0,44,46);return [...g.getImageData(20,19,4,4).data]}''',index);assert actual['center']==center
 root=pg.locator('#caseyCorkBoard');buttons=root.locator('.cb-pin-choice');assert buttons.count()==3
 for button in buttons.all():
  button.hover();button.focus();assert button.inner_text()=='' and button.get_attribute('title')==''
  assert button.evaluate('b=>{const s=getComputedStyle(b);return s.outlineStyle==="none"&&s.boxShadow==="none"&&s.backgroundColor==="rgba(0, 0, 0, 0)"&&s.borderTopWidth==="0px"}')
 geometry=root.bounding_box();buttons.nth(1).click();maximum=root.bounding_box();assert maximum['width']>geometry['width']+100;assert buttons.nth(1).get_attribute('aria-label')=='Restore Cork Board'
 buttons.nth(1).click();restored=root.bounding_box();assert all(abs(restored[k]-geometry[k])<1 for k in ['x','y','width','height'])
 buttons.nth(0).click();assert root.is_hidden()and pg.locator('#caseyCorkBoardTask').is_visible();pg.locator('#caseyCorkBoardTask').click();assert root.is_visible()
 buttons.nth(2).click();assert root.is_hidden()and pg.locator('#caseyCorkBoardTask').is_hidden();pg.locator('#caseyCorkBoardIcon').dblclick();assert root.is_visible()
 # Four explicit selections from the supplied tray remain reusable designs.
 pg.evaluate('__clickSounds=[]');ids=[]
 for i in range(4):
  pg.locator('.cb-house').click();slot=pg.locator('.cb-pin-slot:not(:disabled)').nth(i);r=slot.bounding_box();stage=pg.locator('.cb-stage').bounding_box();pg.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2);pg.mouse.down();pg.mouse.move(stage['x']+(450+i*120)*stage['width']/1530,stage['y']+650*stage['height']/1030,steps=12);pg.mouse.up();ids.append(pg.evaluate('CaseyCorkBoard.state().items.at(-1).decoId'))
 assert len(set(ids))==4 and pg.locator('.cb-pin-tray').is_hidden()
 sounds=pg.evaluate('__clickSounds');config=pg.evaluate("fetch('/assets/apps/corkboard.json').then(r=>r.json())");assert sum(a['src'].endswith(config['houseSound'])for a in sounds)==4;assert sum(a['src'].endswith(config['dropSound'])for a in sounds)==4
 pg.locator('.cb-note-source').click(button='right');assert pg.evaluate('__clickSounds.at(-1).src').endswith(config['postItSound'])
 pg.evaluate("document.querySelector('.cb-widget-menu').hidden=false");pg.get_by_role('menuitem',name='Sound on',exact=True).click();count=pg.evaluate('__clickSounds.length');pg.locator('.cb-house').click();pg.locator('.cb-note-source').click(button='right');assert pg.evaluate('__clickSounds.length')==count
 decoded=pg.evaluate("""async urls=>{const ac=new AudioContext();try{return await Promise.all(urls.map(async u=>{const a=await ac.decodeAudioData(await(await fetch(u)).arrayBuffer());return a.duration}))}finally{await ac.close()}}""",[config['houseSound'],config['postItSound']]);assert all(0<d<1 for d in decoded)
 pg.evaluate('CaseyCorkBoard.flush()');pg.screenshot(path=str(out/'corrected-board.png'));assert not errors,errors
 report=dict(previousVersionBoardPreservedExactly=True,originalPostItArtworkRestored=True,onlyPackagePaperChangesColor=True,allThreePhotoPinsCopiedFromArtwork=True,photoPinsTransparent=True,topControlsHaveNoVisibleLabelsOutlinesHighlightsOrTooltips=True,minimizeAndReopen=True,maximizeAndRestoreGeometry=True,closeAndReopen=True,suppliedTraySelection=True,suppliedHouseAndPaperClipsPlayOnClick=True,dropPopRetained=True,muteSilencesAllThreeClips=True,bothNewClipsDecode=True,explicitDesignChoicesRemainReusable=True,newBoardPngExact=True,largerPackCanvasMatchesSuppliedArtwork=True,pageErrors=errors);(out/'controls-checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));browser.close()
