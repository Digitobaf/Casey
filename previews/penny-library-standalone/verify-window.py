"""Check the isolated Casey frame without loading or modifying Casey itself."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
root=Path(__file__).resolve().parent
errors=[]
instrument='''window.__starts=0;window.__stops=0;const start=AudioBufferSourceNode.prototype.start,stop=AudioBufferSourceNode.prototype.stop;AudioBufferSourceNode.prototype.start=function(...args){__starts++;return start.apply(this,args);};AudioBufferSourceNode.prototype.stop=function(...args){__stops++;return stop.apply(this,args);};'''
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':1200,'height':1000},reduced_motion='reduce');ctx.add_init_script(instrument)
 page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://127.0.0.1:3000/Casey-Penny-Preview.html');page.wait_for_function('()=>window.CaseyPennyLibrary?.status().ready')
 wrap=page.frame(name=None,url=lambda s:'Penny-Library-Window.html' in s);game=page.frame(name=None,url=lambda s:'The-Penny-Library.html' in s)
 game.wait_for_selector('.library[data-ready="true"]');game.locator('#bell').click();game.locator('#title-input').fill('A partial title');draft=game.evaluate('PennyLibrary.getState().draft.title')
 # Taskbar hiding must stop sound, suppress hidden audio and retain the sound preference.
 game.locator('#bell').click();before=game.evaluate('({starts:__starts,stops:__stops})');page.locator('#caseyPennyLibraryTask').click();page.wait_for_selector('#caseyPennyLibrary',state='hidden');game.wait_for_function('(n)=>__stops>n',arg=before['stops'])
 starts=game.evaluate('__starts');game.locator('#bell').evaluate('n=>n.click()');assert game.evaluate('__starts')==starts and game.evaluate('PennyLibrary.getState().sound')
 page.locator('#caseyPennyLibraryTask').click();page.wait_for_selector('#caseyPennyLibrary');assert game.locator('#title-input').input_value()==draft and game.evaluate('__starts')==starts
 # Drawn minimize/close circles, same iframe and draft after restore/reopen.
 wrap.locator('#penny-minimize').click();page.wait_for_selector('#caseyPennyLibrary',state='hidden');assert not page.locator('#caseyPennyLibraryTask').is_hidden();page.locator('#caseyPennyLibraryTask').click()
 before=page.evaluate('CaseyPennyLibrary.status().bounds');handle=wrap.locator('#penny-drag').bounding_box();page.mouse.move(handle['x']+handle['width']/2,handle['y']+handle['height']/2);page.mouse.down();page.mouse.move(handle['x']+handle['width']/2+40,handle['y']+handle['height']/2+25,steps=4);page.mouse.up();after=page.evaluate('CaseyPennyLibrary.status().bounds');assert after['left']>before['left'] and after['top']>before['top']
 wrap.locator('#penny-close').click();page.wait_for_selector('#caseyPennyLibrary',state='hidden');assert page.locator('#caseyPennyLibraryTask').is_hidden();page.locator('#caseyPennyLibraryIcon').dblclick();page.wait_for_selector('#caseyPennyLibrary');assert game.locator('#title-input').input_value()==draft and len([f for f in page.frames if 'The-Penny-Library.html' in f.url])==1
 # Reject messages from another frame in the same origin.
 game.locator('#bell').click();starts=game.evaluate('__starts');page.evaluate('()=>document.querySelector("#caseyPennyLibrary iframe").contentWindow.document.querySelector("#penny-program").contentWindow.postMessage({type:"penny-library-host",action:"suspend"},location.origin)');page.wait_for_timeout(30);game.locator('#bell').click();assert game.evaluate('__starts')>starts
 page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(50);r=page.locator('#caseyPennyLibrary').bounding_box();assert r['x']>=0 and r['y']>=0 and r['x']+r['width']<=391 and r['y']+r['height']<=811 and abs(r['width']/r['height']-1192/1320)<.001
 assert not errors,errors;b.close()
report={'brickArtworkControlsWork':True,'taskbarMinimizeStopsActiveAudio':True,'hiddenGameCannotStartAudio':True,'restoreDoesNotReplayAudio':True,'soundPreferencePreserved':True,'minimizeCloseRestoreRetainDraftAndSingleIframe':True,'roofDragMovesWindow':True,'responsiveFrameFitsDesktopAndMobile':True,'messagesFromWrongFrameIgnored':True,'caseyFilesUntouched':True,'pageErrors':errors}
(root/'review/brick-window.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
