"""The small updater preserves unrelated files and merges only the required board/sound records."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,zipfile
repo=Path(__file__).resolve().parents[2];base=__import__('sys').argv[1]if len(__import__('sys').argv)>1 else'3a6b48185510c715f8f50814943fe5ee6df843d4';kit=repo/'previews/Caseys-Room-Cork-Board-New-Board.zip'
with tempfile.TemporaryDirectory(prefix='corkboard-update-')as temp:
 root=Path(temp);names=['assets/apps/corkboard.js','assets/apps/corkboard.css','assets/apps/corkboard.json','assets/runtime/asset-loader.js','assets/manifest.json','Caseys-Room-with-Mood-Ring.html','assets/apps/lara-pet.js','assets/apps/lara-manifest.json','aim-local/server.mjs'];original={n:subprocess.check_output(['git','show',base+':'+n],cwd=repo)for n in names};original["CASEY'S ROOM MAIN.html"]=b'NEWER INSTALLED HTML';original['aim-local/.env']=b'PRIVATE TEST SENTINEL';original['assets/corkboard/fonts/local.ttf']=b'PRIVATE FONT SENTINEL';manifest=json.loads(original['assets/manifest.json']);manifest['unrelatedLocalMetadata']={'preserve':True};manifest['assets'].append(dict(path='assets/tamascape/audio/newer-local.ogg',bytes=123,sha256='local',mime='audio/ogg'));original['assets/manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
 for n,b in original.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 with zipfile.ZipFile(kit)as z:assert z.testzip()is None;assert len(z.namelist())==10;z.extractall(root)
 config=json.loads((root/'updates/corkboard-board-v3/install.json').read_text());command=['node',str(root/'tools/corkboard/update-board.mjs'),str(root)]
 def unchanged():
  for n,b in original.items():assert(root/n).read_bytes()==b,n
  for f in config['media']:assert not(root/f['path']).exists()
 payload=root/'updates/corkboard-board-v3/assets/apps/corkboard.js';good=payload.read_bytes();payload.write_bytes(good+b'corrupt');r=subprocess.run(command,capture_output=True,text=True);assert r.returncode and'Incomplete Cork Board update'in r.stderr;payload.write_bytes(good);unchanged()
 sound=root/'updates/corkboard-board-v3'/config['media'][0]['path'];good_sound=sound.read_bytes();sound.write_bytes(good_sound+b'corrupt');r=subprocess.run(command,capture_output=True,text=True);assert r.returncode and'Incomplete Cork Board update'in r.stderr;sound.write_bytes(good_sound);unchanged()
 code=f"import {{update}} from {json.dumps((root/'tools/corkboard/update-board.mjs').as_uri())};try{{update({json.dumps(str(root))},{{failAfterWrites:4}});process.exitCode=9}}catch(e){{if(!e.message.includes('Original files were restored'))throw e}}";r=subprocess.run(['node','--input-type=module','-e',code],capture_output=True,text=True);assert r.returncode==0,r.stderr;unchanged()
 r=subprocess.run(command,capture_output=True,text=True);assert r.returncode==0,r.stderr
 for n,b in original.items():
  if n!='assets/manifest.json'and n not in [f['path']for f in config['files']]:assert(root/n).read_bytes()==b,n
 after=json.loads((root/'assets/manifest.json').read_text());assert after['assets']==manifest['assets']+[f for f in config['media']if not any(a['path']==f['path']for a in manifest['assets'])];assert {k:v for k,v in after.items()if k!='assets'}=={k:v for k,v in manifest.items()if k!='assets'}
 for f in config['files']+config['media']:assert hashlib.sha256((root/f['path']).read_bytes()).hexdigest()==f['sha256']
 count=len(list((root/'_migration-backups').iterdir()));r=subprocess.run(command,capture_output=True,text=True);assert r.returncode==0 and'already updated'in r.stdout;assert len(list((root/'_migration-backups').iterdir()))==count
 changed=root/'assets/apps/corkboard.js';changed.write_bytes(changed.read_bytes()+b'\n// unknown local update');unknown=changed.read_bytes();r=subprocess.run(command,capture_output=True,text=True);assert r.returncode and'Newer local Cork Board code'in r.stderr;assert changed.read_bytes()==unknown
 report=dict(baseCommit=base,onlyBoardCodeConfigAndSuppliedMediaInstalled=True,onlyNewMediaRecordsMerged=True,fontLoaderHtmlOtherAppsAndPrivateFilesPreserved=True,corruptPayloadRejectedBeforeWrites=True,failedWritesRolledBack=True,idempotent=True,unknownLocalCodePreserved=True,noFontOrExistingArtworkInKit=True);(repo/('tools/corkboard/board-installer-'+base[:7]+'.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
