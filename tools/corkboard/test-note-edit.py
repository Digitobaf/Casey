"""Native pointer clicks must reach a placed note, not just its dragging container."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import argparse,atexit,json,shutil,subprocess
repo=Path(__file__).resolve().parents[2];parser=argparse.ArgumentParser();parser.add_argument('--report-dir',type=Path,required=True);parser.add_argument('--desktop-scale',type=float,default=1);args=parser.parse_args();out=args.report_dir.resolve();out.mkdir(parents=True,exist_ok=True)
server=subprocess.Popen(['node',str(repo/'tools/simpom-casey/test-server.mjs'),str(repo)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);port=server.stdout.readline().strip();atexit.register(lambda:(server.terminate(),server.wait()))
with sync_playwright()as p:
 browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=browser.new_page(viewport={'width':1450,'height':1050});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 def open_board():
  pg.wait_for_function('!!window.CaseyCorkBoard');pg.evaluate('s=>{const n=document.querySelector("#screen");n.style.transform="scale("+s+")";n.style.transformOrigin="0 0"}',args.desktop_scale);pg.locator('#caseyCorkBoardIcon').dblclick();pg.wait_for_function('CaseyCorkBoard.status().loaded&&!CaseyCorkBoard.status().busy')
 pg.goto('http://127.0.0.1:'+port);open_board()
 def pt(x,y):
  r=pg.locator('.cb-stage').bounding_box();return r['x']+x*r['width']/1530,r['y']+y*r['height']/1030
 def drag(locator,x,y):
  r=locator.bounding_box();pg.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2);pg.mouse.down();pg.mouse.move(*pt(x,y),steps=14);pg.mouse.up()
 drag(pg.locator('.cb-note-source'),450,400);editor=pg.get_by_role('textbox',name='Post-it text');editor.fill('First version');editor.press('Escape');pg.evaluate('CaseyCorkBoard.flush()');pg.reload();open_board();note=pg.locator('.cb-note');original=pg.evaluate('CaseyCorkBoard.state().items[0]')
 pg.evaluate("window.__noteClicks=[];for(const type of ['click','dblclick'])document.querySelector('#caseyCorkBoard').addEventListener(type,e=>__noteClicks.push({type,target:e.target.className,detail:e.detail}),true)")
 note.dblclick();pg.wait_for_timeout(150)
 assert editor.count()==1,pg.evaluate('__noteClicks')
 assert editor.input_value()=='First version';assert editor.evaluate('n=>document.activeElement===n');editor.fill('Edited after a real double-click');editor.press('Escape');pg.evaluate('CaseyCorkBoard.flush()');pg.reload();open_board();assert pg.evaluate('CaseyCorkBoard.state().items[0].text')=='Edited after a real double-click'
 # A normal click and a drag still select/move; they must not unexpectedly edit.
 note=pg.locator('.cb-note');note.click();assert editor.count()==0;drag(note,650,520);assert editor.count()==0;changed=pg.evaluate('CaseyCorkBoard.state().items[0]');assert abs(changed['x']-original['x'])>100
 note.dblclick();assert editor.count()==1;editor.fill('Saved after dragging');pg.mouse.click(*pt(950,750));assert editor.count()==0;assert pg.evaluate('CaseyCorkBoard.state().items[0].text')=='Saved after dragging'
 # The egg man and frame menu both clear immediately, with no dialog.
 pg.locator('.cb-egg-man').click();pg.wait_for_function('!CaseyCorkBoard.state().items.length&&!CaseyCorkBoard.status().busy');assert pg.get_by_role('alertdialog').count()==0
 drag(pg.locator('.cb-note-source'),450,400);editor.fill('Clear from menu');editor.press('Escape');pg.mouse.click(*pt(20,20),button='right');pg.get_by_role('menuitem',name='Clear Board',exact=True).click();pg.wait_for_function('!CaseyCorkBoard.state().items.length&&!CaseyCorkBoard.status().busy');assert pg.get_by_role('alertdialog').count()==0
 pg.reload();open_board();assert pg.evaluate('CaseyCorkBoard.state().items.length')==0;assert not errors,errors
 report=dict(desktopScale=args.desktop_scale,nativeDoubleClickEditsSavedNote=True,editorReceivesKeyboardFocus=True,editedTextSurvivesReload=True,normalClickAndDragRetained=True,editAfterDragging=True,blurSavesText=True,eggManClearsImmediately=True,frameMenuClearsImmediately=True,clearSurvivesReload=True,pageErrors=errors);(out/'note-edit-checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));browser.close()
