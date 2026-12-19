"""Verify local fonts, per-note cycling/persistence, legacy notes and selective installation."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import atexit,json,shutil,subprocess,tempfile
repo=Path(__file__).resolve().parents[2];out=Path('/workspace/corkboard-checks/note-fonts');out.mkdir(parents=True,exist_ok=True);base='6f70847';spec=json.loads((repo/'updates/corkboard-fonts-v1/patches.json').read_text());report={}
font_roots=['/workspace/attachments/d1646e74-1152-45d9-9d26-c30daf4f0f87','/workspace/attachments/57c43868-7a0b-4cfb-b709-24e36337ee51'];module=(repo/'tools/corkboard/add-note-fonts.mjs').as_uri()
with tempfile.TemporaryDirectory()as td:
 for mode in ['plain','custom','crlf','rollback','missing','unknown']:
  root=Path(td)/mode;(root/'assets/apps').mkdir(parents=True);original={}
  for ext in ['js','css']:
   name='assets/apps/corkboard.'+ext;b=subprocess.check_output(['git','show',base+':'+name],cwd=repo)
   if mode=='custom':b+=b'\n/* preserve this local extension */\n'
   if mode=='crlf':b=b'\xef\xbb\xbf'+b.replace(b'\n',b'\r\n')
   if mode=='unknown'and ext=='js':b=b.replace(b'function startEdit(',b'function differentEditor(')
   (root/name).write_bytes(b);original[name]=b
  manifest=json.loads(subprocess.check_output(['git','show',base+':assets/manifest.json'],cwd=repo));manifest['localKeep']='retain';(root/'assets/manifest.json').write_text(json.dumps(manifest));original['assets/manifest.json']=(root/'assets/manifest.json').read_bytes()
  (root/'sentinel.txt').write_text('Keep every unrelated file.');roots=[]if mode=='missing'else font_roots
  code='import{install}from '+json.dumps(module)+';console.log(JSON.stringify(install(process.argv[1],{fontRoots:'+json.dumps(roots)+',failAfterWrites:'+('1'if mode=='rollback'else'Infinity')+'})));'
  r=subprocess.run(['node','--input-type=module','-e',code,str(root)],cwd=repo,capture_output=True,text=True)
  if mode in ['rollback','missing','unknown']:
   assert r.returncode!=0,(mode,r.stdout)
   for name,b in original.items():assert(root/name).read_bytes()==b
   assert not list((root/'assets').rglob('*.woff2'))
  else:
   assert r.returncode==0,r.stderr
   for name in ['assets/apps/corkboard.js','assets/apps/corkboard.css']:
    expected=(repo/name).read_bytes()
    if mode=='custom':expected+=b'\n/* preserve this local extension */\n'
    if mode=='crlf':expected=b'\xef\xbb\xbf'+expected.replace(b'\n',b'\r\n')
    assert(root/name).read_bytes()==expected,name
   m=json.loads((root/'assets/manifest.json').read_text());assert m['localKeep']=='retain' and len(m['assets'])==len(manifest['assets'])+2
   again=subprocess.run(['node','--input-type=module','-e',code,str(root)],capture_output=True,text=True);assert again.returncode==0 and '"changed":0'in again.stdout
  assert(root/'sentinel.txt').read_text()=='Keep every unrelated file.'
report['selectiveInstallBackupRepeatRollbackCrLfLocalAdditions']=True
server=subprocess.Popen(['node',str(repo/'tools/simpom-casey/test-server.mjs'),str(repo)],stdout=subprocess.PIPE,text=True);port=server.stdout.readline().strip();atexit.register(lambda:(server.terminate(),server.wait()))
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);page=b.new_page(viewport={'width':1450,'height':1050});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 def open_board():
  page.wait_for_function('!!window.CaseyCorkBoard');page.locator('#caseyCorkBoardIcon').dblclick();page.wait_for_function('CaseyCorkBoard.status().loaded&&!CaseyCorkBoard.status().busy')
 page.goto('http://127.0.0.1:'+port);open_board()
 def pt(x,y):
  r=page.locator('.cb-stage').bounding_box();return r['x']+x*r['width']/1530,r['y']+y*r['height']/1030
 def drag(locator,x,y):
  r=locator.bounding_box();page.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2);page.mouse.down();page.mouse.move(*pt(x,y),steps=12);page.mouse.up()
 drag(page.locator('.cb-note-source'),450,400);editor=page.get_by_role('textbox',name='Post-it text');editor.fill('A small note 0123.');original=page.evaluate('CaseyCorkBoard.state().items[0]');cycle=page.get_by_role('button',name='Change Post-it font',exact=True)
 assert cycle.count()==1
 for family in ['TheScore','SilenceBear','Corkboard Webcomic']:
  editor.evaluate('n=>n.setSelectionRange(2,7)');cycle.click();page.wait_for_function('(family)=>document.fonts.check("27px "+JSON.stringify(family))',arg=family)
  assert family in editor.evaluate('n=>getComputedStyle(n).fontFamily')
  assert editor.evaluate('n=>document.activeElement===n&&n.selectionStart===2&&n.selectionEnd===7')
  after=page.evaluate('CaseyCorkBoard.state().items[0]');assert after['font']==family and all(after[k]==original[k]for k in ['id','x','y','w','h','angle','text'])
  page.locator('.cb-note').screenshot(path=str(out/(family.replace(' ','-')+'.png')))
 cycle.click();editor.press('Escape');assert cycle.count()==0;page.evaluate('CaseyCorkBoard.flush()');page.reload();open_board();assert page.evaluate('CaseyCorkBoard.state().items[0].font')=='TheScore';assert 'TheScore'in page.locator('.cb-note-text').evaluate('n=>getComputedStyle(n).fontFamily')
 drag(page.locator('.cb-note-source'),760,440);editor.fill('Independent font');assert page.evaluate('CaseyCorkBoard.state().items[1].font')=='Corkboard Webcomic';cycle.focus();page.keyboard.press('Enter');assert page.evaluate('CaseyCorkBoard.state().items[1].font')=='TheScore';assert editor.evaluate('n=>document.activeElement===n');editor.press('Escape')
 # Legacy note keeps all existing fields and falls back to the prior default.
 page.evaluate("async()=>{await CaseyCorkBoard.flush();const d=await new Promise(r=>{const q=indexedDB.open(CaseyCorkBoard.database);q.onsuccess=()=>r(q.result)});await new Promise(r=>{const t=d.transaction('board','readwrite'),s=t.objectStore('board'),q=s.get('current');q.onsuccess=()=>{delete q.result.items[0].font;s.put(q.result,'current')};t.oncomplete=r});d.close()}")
 page.reload();open_board();assert 'Corkboard Webcomic'in page.locator('.cb-note-text').first.evaluate('n=>getComputedStyle(n).fontFamily');assert page.evaluate('CaseyCorkBoard.state().items[0].text')=='A small note 0123.'
 page.evaluate("Promise.all([document.fonts.load('27px TheScore'),document.fonts.load('27px SilenceBear')])")
 assert page.evaluate("document.fonts.check('27px TheScore')&&document.fonts.check('27px SilenceBear')")
 assert not errors,errors;b.close()
report.update(fontsDecodeAndRender=True,fontCyclingPreservesFocusSelectionTextAndGeometry=True,perNoteFontPersists=True,independentNotes=True,legacyNotesKeepDefault=True,keyboardFontSwitch=True,aaOnlyDuringEditing=True,noPageErrors=True)
(repo/'tools/corkboard/note-fonts-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
