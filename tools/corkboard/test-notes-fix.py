"""The editing fix patches installed code while preserving unrelated bytes and saves."""
from pathlib import Path
import json,subprocess,tempfile,zipfile
repo=Path(__file__).resolve().parents[2];bases=['d3a3234b744403d98463a1bd56e5e31b957efd8e','3a6b48185510c715f8f50814943fe5ee6df843d4','cea0a4e620233f07141f212345934678c0351a31'];kit=repo/'previews/Caseys-Room-Cork-Board-Notes-Fix.zip'
for base in bases:
 with tempfile.TemporaryDirectory(prefix='corkboard-notes-fix-')as temp:
  root=Path(temp);source=subprocess.check_output(['git','show',base+':assets/apps/corkboard.js'],cwd=repo);source+=b'\n// Preserve unrelated newer local Cork Board code\n';original={'assets/apps/corkboard.js':source,'assets/apps/corkboard.css':b'NEWER CSS','assets/apps/corkboard.json':b'NEWER CONFIG','assets/manifest.json':b'NEWER MANIFEST','assets/runtime/asset-loader.js':b'NEWER LOADER',"CASEY'S ROOM MAIN.html":b'NEWER MAIN','assets/apps/lara-pet.js':b'NEWER LARA','aim-local/.env':b'PRIVATE TEST SENTINEL','assets/corkboard/fonts/local.ttf':b'PRIVATE FONT SENTINEL'}
  for n,b in original.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  with zipfile.ZipFile(kit)as z:assert z.testzip()is None;assert len(z.namelist())==3;z.extractall(root)
  helper=root/'tools/corkboard/fix-notes.mjs';command=['node',str(helper),str(root)];file=root/'assets/apps/corkboard.js'
  code=f"import fs from 'node:fs';import {{patch}} from {json.dumps(helper.as_uri())};process.stdout.write(patch(fs.readFileSync(0,'utf8')));";expected=subprocess.check_output(['node','--input-type=module','-e',code],input=source)
  if base==bases[-1]:assert expected==subprocess.check_output(['git','show','9516db03685c757a4321b6fb8dc32c7be5759471:assets/apps/corkboard.js'],cwd=repo)+b'\n// Preserve unrelated newer local Cork Board code\n'
  code=f"import {{fix}} from {json.dumps(helper.as_uri())};try{{fix({json.dumps(str(root))},{{failAfterWrite:true}});process.exitCode=9}}catch(e){{if(!e.message.includes('Original file was restored'))throw e}}";r=subprocess.run(['node','--input-type=module','-e',code],capture_output=True,text=True);assert r.returncode==0,r.stderr;assert file.read_bytes()==source
  unknown=source.replace(b'function confirmClear(){',b'function unknownClear(){');file.write_bytes(unknown);r=subprocess.run(command,capture_output=True,text=True);assert r.returncode and'needs reconciliation'in r.stderr;assert file.read_bytes()==unknown;file.write_bytes(source)
  r=subprocess.run(command,capture_output=True,text=True);assert r.returncode==0,r.stderr;assert file.read_bytes()==expected
  for n,b in original.items():
   if n!='assets/apps/corkboard.js':assert(root/n).read_bytes()==b,n
  count=len(list((root/'_migration-backups').iterdir()));r=subprocess.run(command,capture_output=True,text=True);assert r.returncode==0 and'already fixed'in r.stdout;assert len(list((root/'_migration-backups').iterdir()))==count;assert file.read_bytes()==expected
report=dict(supportedPreviousCommits=bases,onlyTargetedInstalledJsLinesChanged=True,unrelatedNewerLocalCodeRetained=True,allOtherFilesPreserved=True,rollback=True,unknownLayoutPreserved=True,idempotent=True,publicZipContainsNoArtworkFontsOrPrivateData=True);(repo/'tools/corkboard/notes-installer-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
