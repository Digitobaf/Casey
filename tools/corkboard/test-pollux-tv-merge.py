"""Reproduce the actual uploaded CSS rejection and retain its TV animation through update."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import zipfile,io,json,subprocess,tempfile,hashlib,shutil,atexit
repo=Path(__file__).resolve().parents[2];provenance=json.loads((repo/'tools/corkboard/pollux-tv-source.json').read_text());oldcommit='2649c891a06970d497497e6ca63704ecc4251b98'
with tempfile.TemporaryDirectory(prefix='pollux-corkboard-')as temp:
 root=Path(temp);original={}
 for name in ['corkboard.js','corkboard.css','corkboard.json']:
  data=subprocess.check_output(['git','show','1d156b979b72fbab777d3b2650e050f7a283fd4a:assets/apps/'+name],cwd=repo)
  if name.endswith('.css'):data+=provenance['animationCss'].encode()
  if name.endswith('.json'):data=subprocess.check_output(['node','-e',"process.stdout.write(JSON.stringify(JSON.parse(require('fs').readFileSync(0,'utf8')),null,2)+'\\n')"],input=data)
  assert hashlib.sha256(data).hexdigest()==provenance['files'][name];original['assets/apps/'+name]=data
 original['assets/manifest.json']=subprocess.check_output(['git','show','1d156b979b72fbab777d3b2650e050f7a283fd4a:assets/manifest.json'],cwd=repo);original[provenance['existingSpritePath']]=b'KEEP THE ACTUAL INSTALLED TV SPRITE';original["CASEY'S ROOM MAIN.html"]=b'KEEP NEWER MAIN';original['assets/apps/lara-pet.js']=b'KEEP NEWER LARA'
 for name,b in original.items():p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 with zipfile.ZipFile(io.BytesIO(subprocess.check_output(['git','show',oldcommit+':previews/Caseys-Room-Cork-Board-Revisions.zip'],cwd=repo)))as z:z.extractall(root)
 r=subprocess.run(['node',str(root/'tools/corkboard/apply-revisions.mjs'),str(root)],capture_output=True,text=True);assert r.returncode and'needs reconciliation'in r.stderr,r.stderr
 for name,b in original.items():assert(root/name).read_bytes()==b
 with zipfile.ZipFile(repo/'previews/Caseys-Room-Cork-Board-Installer-Fix.zip')as z:z.extractall(root)
 r=subprocess.run(['node',str(root/'tools/corkboard/apply-revisions.mjs'),str(root)],capture_output=True,text=True);assert r.returncode==0,r.stderr
 assert(root/'assets/apps/corkboard.js').read_bytes()==(repo/'assets/apps/corkboard.js').read_bytes();assert(root/'assets/apps/corkboard.css').read_bytes()==(repo/'assets/apps/corkboard.css').read_bytes();assert provenance['animationCss'].encode()in(root/'assets/apps/corkboard.css').read_bytes();assert len(json.loads((root/'assets/apps/corkboard.json').read_text())['decorations'])==76
 for name in [provenance['existingSpritePath'],"CASEY'S ROOM MAIN.html",'assets/apps/lara-pet.js']:assert(root/name).read_bytes()==original[name]
 assert(root/'Cork Board Update Result.txt').is_file()
server=subprocess.Popen(['node',str(repo/'tools/simpom-casey/test-server.mjs'),str(repo)],stdout=subprocess.PIPE,text=True);port=server.stdout.readline().strip();atexit.register(lambda:(server.terminate(),server.wait()))
# The existing sprite remains on the user's PC and is not part of this upload. A synthetic test-only
# pixel exercises CSS timing/placement and hit testing without replacing that artwork in the kit.
fixture=io.BytesIO();Image.new('RGBA',(2,2),(120,170,60,255)).save(fixture,format='PNG')
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1450,'height':1050});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.route('**/'+provenance['existingSpritePath'],lambda route:route.fulfill(body=fixture.getvalue(),content_type='image/png'));pg.goto('http://127.0.0.1:'+port);pg.wait_for_function('!!window.CaseyCorkBoard');pg.locator('#caseyCorkBoardIcon').dblclick();pg.wait_for_function('CaseyCorkBoard.status().loaded&&!CaseyCorkBoard.status().busy')
 def style():return pg.locator('.cb-items').evaluate('n=>{const s=getComputedStyle(n,"::before");return {name:s.animationName,duration:s.animationDuration,transform:s.transform,url:s.backgroundImage,pointerEvents:s.pointerEvents}}')
 first=style();pg.wait_for_timeout(750);second=style();assert first['name']=='cb-dog-breathe'and first['duration']=='2.8s'and first['pointerEvents']=='none';assert provenance['existingSpritePath']in first['url'];assert first['transform']!=second['transform'],(first,second)
 with pg.expect_file_chooser()as chooser:pg.get_by_role('button',name='Import images',exact=True).click()
 chooser.value.set_files([]);pg.locator('.cb-house').click();assert pg.get_by_role('dialog',name='Special pins',exact=True).is_visible();assert pg.locator('.cb-pin-slot canvas').count()==25;assert not errors,errors;b.close()
report=dict(actualUploadedInstallerRejectionReproduced=True,actualUploadedFilesUpgradeWithSmallRepair=True,polluxAnimationCssPreservedByteForByte=True,existingSpriteFileAndPathUnchanged=True,all76DesignsInstalled=True,tvBreathingTransformsAnimate=True,tvImportClickRemainsAvailable=True,ceramicSelectionTrayWorks=True,mainAndLaraUnchanged=True,browserCheckUsesSyntheticSpriteBecauseOriginalBinaryWasNotUploaded=True,pageErrors=errors);(repo/'tools/corkboard/pollux-tv-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
