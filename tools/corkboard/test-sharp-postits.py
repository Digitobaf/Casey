"""Check selective installation of regenerated Post-it art without replacing local app code."""
from pathlib import Path
import json,subprocess,tempfile,zipfile
repo=Path(__file__).resolve().parents[2];base='9516db03685c757a4321b6fb8dc32c7be5759471';kit=repo/'previews/Caseys-Room-Cork-Board-Sharp-Post-its.zip'
with tempfile.TemporaryDirectory(prefix='corkboard-sharp-')as temp:
 root=Path(temp);original={n:subprocess.check_output(['git','show',base+':'+n],cwd=repo)for n in ['assets/apps/corkboard.js','assets/apps/corkboard.json','assets/manifest.json','assets/apps/corkboard.css','assets/runtime/asset-loader.js','assets/apps/lara-pet.js','assets/apps/lara-manifest.json','Caseys-Room-with-Mood-Ring.html']};original['assets/apps/corkboard.js']+=b'\n// newer unrelated local code\n';original["CASEY'S ROOM MAIN.html"]=b'NEWER MAIN';original['aim-local/.env']=b'PRIVATE TEST SENTINEL';original['assets/corkboard/fonts/local.ttf']=b'PRIVATE FONT SENTINEL'
 for name in ['assets/apps/corkboard.json','assets/manifest.json']:
  d=json.loads(original[name]);d['unrelatedLocalMetadata']={'preserve':True};original[name]=(json.dumps(d,indent=2)+'\n').encode()
 for n,b in original.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 with zipfile.ZipFile(kit)as z:assert z.testzip()is None and len(z.namelist())==5;z.extractall(root)
 spec=json.loads((root/'updates/corkboard-sharp-postits/install.json').read_text());helper=root/'tools/corkboard/sharpen-postits.mjs';command=['node',str(helper),str(root)]
 def unchanged():
  for n,b in original.items():assert(root/n).read_bytes()==b,n
  assert not(root/spec['media']['path']).exists()
 image=root/'updates/corkboard-sharp-postits'/spec['media']['path'];good=image.read_bytes();image.write_bytes(good+b'bad');r=subprocess.run(command,capture_output=True,text=True);assert r.returncode and'Incomplete Post-it artwork'in r.stderr;image.write_bytes(good);unchanged()
 js=root/'assets/apps/corkboard.js';js.write_bytes(js.read_bytes().replace(b'function drawPad()',b'function unknownPad()'));unknown=js.read_bytes();r=subprocess.run(command,capture_output=True,text=True);assert r.returncode and'needs reconciliation'in r.stderr;assert js.read_bytes()==unknown;js.write_bytes(original['assets/apps/corkboard.js']);unchanged()
 code=f"import {{install}} from {json.dumps(helper.as_uri())};try{{install({json.dumps(str(root))},{{failAfterWrites:3}});process.exitCode=9}}catch(e){{if(!e.message.includes('Original files were restored'))throw e}}";r=subprocess.run(['node','--input-type=module','-e',code],capture_output=True,text=True);assert r.returncode==0,r.stderr;unchanged()
 r=subprocess.run(command,capture_output=True,text=True);assert r.returncode==0,r.stderr
 assert js.read_bytes()==(repo/'assets/apps/corkboard.js').read_bytes()+b'\n// newer unrelated local code\n'
 after=json.loads((root/'assets/apps/corkboard.json').read_text());before=json.loads(original['assets/apps/corkboard.json']);assert{k:v for k,v in after.items()if k not in ['postItArt','postItPaperLuma']}==before;assert after['postItArt']=='/'+spec['media']['path'];before=json.loads(original['assets/manifest.json']);after=json.loads((root/'assets/manifest.json').read_text());assert after['assets']==before['assets']+[spec['media']];assert{k:v for k,v in after.items()if k!='assets'}=={k:v for k,v in before.items()if k!='assets'}
 for n,b in original.items():
  if n not in ['assets/apps/corkboard.js','assets/apps/corkboard.json','assets/manifest.json']:assert(root/n).read_bytes()==b,n
 count=len(list((root/'_migration-backups').iterdir()));r=subprocess.run(command,capture_output=True,text=True);assert r.returncode==0 and'already installed'in r.stdout;assert len(list((root/'_migration-backups').iterdir()))==count
 report=dict(onlyPostItRendererPatched=True,unrelatedNewerLocalCodePreserved=True,onlyTwoConfigFieldsAndOneMediaRecordAdded=True,artworkFontsCssHtmlLoaderLaraPrivateFilesPreserved=True,corruptPayloadRejectedBeforeWrites=True,unknownRendererPreserved=True,rollback=True,idempotent=True);(repo/'tools/corkboard/sharp-postits-installer-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
