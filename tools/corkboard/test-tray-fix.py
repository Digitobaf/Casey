"""Verify continuous tray pixels, transparent thumb, house styling and selective installation."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import argparse,atexit,json,shutil,subprocess,tempfile,zipfile
repo=Path(__file__).resolve().parents[2];parser=argparse.ArgumentParser();parser.add_argument('--report-dir',type=Path,required=True);out=parser.parse_args().report_dir.resolve();out.mkdir(parents=True,exist_ok=True)
base='d1e504e341dc66b0b3e0576be636721c703d1628';module=(repo/'tools/corkboard/fix-tray-scrollbar.mjs').as_uri();report={}
def installed(root,fail=False):
 script="import{fix}from "+json.dumps(module)+";console.log(JSON.stringify(fix(process.argv[1],{failAfterWrites:"+('1'if fail else'Infinity')+"})));"
 return subprocess.run(['node','--input-type=module','-e',script,str(root)],capture_output=True,text=True)
with tempfile.TemporaryDirectory()as td:
 for mode in ['plain','custom','crlf','rollback','unknown']:
  root=Path(td)/mode;(root/'assets/apps').mkdir(parents=True);original={};expected={}
  for ext in ['js','css']:
   name='assets/apps/corkboard.'+ext;a=subprocess.check_output(['git','show',base+':'+name],cwd=repo);b=(repo/name).read_bytes()
   if mode=='custom':a+=b'\n/* unrelated local addition: retain verbatim */\n';b+=b'\n/* unrelated local addition: retain verbatim */\n'
   if mode=='crlf':a=b'\xef\xbb\xbf'+a.replace(b'\n',b'\r\n');b=b'\xef\xbb\xbf'+b.replace(b'\n',b'\r\n')
   if mode=='unknown'and ext=='css':a=a.replace(b'.cb-picker-rail{',b'.cb-picker-rail-unknown{')
   (root/name).write_bytes(a);original[name]=a;expected[name]=b
  sentinel=root/'keep.txt';sentinel.write_bytes(b'Unrelated files and state stay untouched.');r=installed(root,mode=='rollback')
  if mode in ['rollback','unknown']:
   assert r.returncode!=0,(mode,r.stdout,r.stderr)
   for n,b in original.items():assert(root/n).read_bytes()==b
  else:
   assert r.returncode==0,r.stderr
   for n,b in expected.items():assert(root/n).read_bytes()==b,n
   backups=list((root/'_migration-backups').glob('corkboard-tray-*'));assert len(backups)==1
   for n,b in original.items():assert(backups[0]/n).read_bytes()==b
   again=installed(root);assert again.returncode==0 and '"changed":0'in again.stdout,again.stderr
   assert len(list((root/'_migration-backups').glob('corkboard-tray-*')))==1
  assert sentinel.read_bytes()==b'Unrelated files and state stay untouched.'
 report.update(selectiveInstallerPreservesLocalAdditions=True,windowsCrLfBomPreserved=True,repeatInstallSafe=True,originalBytesBackedUp=True,failedWritesRolledBack=True,unknownRendererRefusedWithoutWrites=True)
 with zipfile.ZipFile(repo/'previews/Caseys-Room-Cork-Board-Tray-Fix.zip')as z:
  assert z.testzip()is None and len(z.namelist())==5
  assert not any(n.startswith('assets/')for n in z.namelist())
 report['patchOnlyPackageVerified']=True
server=subprocess.Popen(['node',str(repo/'tools/simpom-casey/test-server.mjs'),str(repo)],stdout=subprocess.PIPE,text=True);port=server.stdout.readline().strip();atexit.register(lambda:(server.terminate(),server.wait()))
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':2400,'height':1800});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto('http://127.0.0.1:'+port);pg.wait_for_function('!!window.CaseyCorkBoard');pg.locator('#caseyCorkBoardIcon').dblclick();pg.wait_for_function('CaseyCorkBoard.status().loaded&&!CaseyCorkBoard.status().busy');pg.get_by_role('button',name='Maximize Cork Board',exact=True).click();saved=pg.evaluate('CaseyCorkBoard.state()');house=pg.locator('.cb-house');house.hover()
 def no_box():
  s=house.evaluate('n=>{const s=getComputedStyle(n);return{outline:s.outlineStyle,shadow:s.boxShadow,background:s.backgroundColor,border:s.borderTopWidth}}');assert s==dict(outline='none',shadow='none',background='rgba(0, 0, 0, 0)',border='0px'),s
 no_box();house.focus();no_box();house.evaluate("n=>n.classList.add('cb-return-hot')");no_box();house.evaluate("n=>n.classList.remove('cb-return-hot')");assert house.get_attribute('title')=='';house.click()
 pg.wait_for_function('document.querySelector(".cb-picker-thumb canvas").width===68')
 pixels=pg.evaluate('''async()=>{const art=document.querySelector('.cb-picker-art'),g=art.getContext('2d'),image=new Image();image.src=(await(await fetch('/assets/apps/corkboard.json')).json()).pinPickerArt;await image.decode();const c=document.createElement('canvas');c.width=c.height=1254;const ctx=c.getContext('2d');ctx.drawImage(image,0,0);const a=g.getImageData(0,0,1254,1254).data,b=ctx.getImageData(0,0,1254,1254).data;let outside=0;for(let y=0;y<1254;y++)for(let x=0;x<1254;x++){if(x>=1104&&x<1204&&y>=218&&y<1050)continue;const i=(y*1254+x)*4;for(let k=0;k<4;k++)if(a[i+k]!==b[i+k])outside++;}const values=[];for(let y=250;y<1000;y++)values.push(...a.slice((y*1254+1152)*4,(y*1254+1152)*4+3));const thumb=document.querySelector('.cb-picker-thumb canvas'),t=thumb.getContext('2d');return{outside,grooveRange:Math.max(...values)-Math.min(...values),corner:t.getImageData(0,0,1,1).data[3],center:t.getImageData(34,Math.floor(thumb.height/2),1,1).data[3]}}''')
 assert pixels['outside']==0 and pixels['grooveRange']<15 and pixels['corner']==0 and pixels['center']==255,pixels
 slider=pg.get_by_role('slider',name='Special pins scrollbar')
 for row in range(12):
  if row in [0,5,11]:
   r=pg.locator('.cb-pin-tray').bounding_box();pg.screenshot(path=str(out/f'scrollbar-{row}.png'),clip=dict(x=r['x']+r['width']*.872,y=r['y']+r['height']*.075,width=r['width']*.095,height=r['height']*.835))
  if row<11:pg.get_by_role('button',name='Scroll special pins down',exact=True).click()
 assert slider.get_attribute('aria-valuenow')=='11';pg.keyboard.press('Escape');assert pg.evaluate('CaseyCorkBoard.state()')==saved
 css=(repo/'assets/apps/corkboard.css').read_bytes();old=subprocess.check_output(['git','show',base+':assets/apps/corkboard.css'],cwd=repo);marker=b'/* Duck Hunt dog breathing';assert css[css.index(marker):]==old[old.index(marker):]
 assert not errors,errors
 report.update(trayPixelsOutsideGrooveUnchanged=True,continuousGrooveNoHorizontalSeams=True,thumbCornersTransparent=True,thumbCenterOpaque=True,hoverFocusReturnHouseBoxRemoved=True,houseOpensTray=True,scrollbarTopMiddleBottomInspected=True,openingAndScrollingPreserveBoardState=True,polluxTvBlockPreservedByteForByte=True,pageErrors=errors,pixels=pixels);b.close()
(out/'tray-fix-checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
