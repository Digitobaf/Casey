"""Preserve actual installed Casey files while adding Cork Board and importing a local font."""
from pathlib import Path
import argparse,subprocess,tempfile,zipfile,json,hashlib
repo=Path(__file__).resolve().parents[2];parser=argparse.ArgumentParser();parser.add_argument('kit',type=Path);parser.add_argument('font',type=Path);args=parser.parse_args();base='103689fed38bc25312b8fc86a220ea307f201f5c'
with tempfile.TemporaryDirectory(prefix='corkboard-install-')as temp:
 root=Path(temp);original={n:subprocess.check_output(['git','show',base+':'+n],cwd=repo)for n in ['assets/runtime/asset-loader.js','assets/manifest.json','Caseys-Room-with-Mood-Ring.html','assets/apps/lara-pet.js','assets/apps/lara-manifest.json','assets/apps/simpom/player.js','assets/apps/automaton.js','assets/apps/tamascape.html','aim-local/server.mjs']};original['assets/runtime/asset-loader.js']+=b'\n// Newer unrelated local loader edit\n';m=json.loads(original['assets/manifest.json']);m['assets'].append(dict(path='assets/tamascape/audio/newer-pollux.ogg',sha256='local',bytes=7,mime='audio/ogg'));original['assets/manifest.json']=(json.dumps(m,indent=2)+'\n').encode();original["CASEY'S ROOM MAIN.html"]=b'PROTECTED INSTALLED MAIN';original['aim-local/.env']=b'PRIVATE TEST SENTINEL'
 for n,b in original.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 with zipfile.ZipFile(args.kit)as z:assert not any(n.endswith(('.ttf','.otf','.env','.html'))for n in z.namelist());z.extractall(root)
 config=json.loads((root/'updates/corkboard-v1/install.json').read_text());cmd=['node',str(root/'tools/corkboard/install.mjs'),str(root),str(args.font.resolve())]
 def unchanged():
  for n,b in original.items():assert(root/n).read_bytes()==b,n
  for f in config['files']+config['media']+[config['font']]:assert not(root/f['path']).exists(),f['path']
 f=config['media'][0];p=root/'updates/corkboard-v1'/f['path'];good=p.read_bytes();p.write_bytes(good+b'corrupt');r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode and'Incomplete Cork Board artwork'in r.stderr;p.write_bytes(good);unchanged()
 badfont=root/'wrong.ttf';badfont.write_bytes(b'wrong font');r=subprocess.run(cmd[:-1]+[str(badfont)],capture_output=True,text=True);assert r.returncode and'original Webcomic.ttf'in r.stderr;unchanged()
 code=f"import {{install}} from {json.dumps((root/'tools/corkboard/install.mjs').as_uri())};try{{install({json.dumps(str(root))},{{fontSource:{json.dumps(str(args.font.resolve()))},failAfterWrites:6}});process.exitCode=9}}catch(e){{if(!e.message.includes('Original files were restored'))throw e}}";r=subprocess.run(['node','--input-type=module','-e',code],capture_output=True,text=True);assert r.returncode==0,r.stderr;unchanged()
 r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0,r.stderr
 for n,b in original.items():
  if n not in ['assets/runtime/asset-loader.js','assets/manifest.json']:assert(root/n).read_bytes()==b,n
 after=json.loads((root/'assets/manifest.json').read_text());assert after['assets'][:len(m['assets'])]==m['assets'];assert after['apps'][:len(m['apps'])]==m['apps'];assert{k:v for k,v in after.items()if k not in ['apps','assets']}=={k:v for k,v in m.items()if k not in ['apps','assets']}
 loader=(root/'assets/runtime/asset-loader.js').read_bytes();assert loader.startswith(original['assets/runtime/asset-loader.js']);assert loader.count(b'BEGIN CASEY CORK BOARD MODULE LOADER')==1
 for f in config['files']+config['media']+[config['font']]:assert hashlib.sha256((root/f['path']).read_bytes()).hexdigest()==f['sha256']
 count=len(list((root/'_migration-backups').iterdir()));r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0 and'already installed'in r.stdout;assert len(list((root/'_migration-backups').iterdir()))==count
 p=root/'assets/apps/corkboard.js';p.write_bytes(p.read_bytes()+b'\n// newer local board code');r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode and'Newer local Cork Board code'in r.stderr
 report=dict(allHtmlIncludingProtectedMainByteIdentical=True,otherProgramsAndPrivateFilesUnchanged=True,newerLoaderBytesPreserved=True,allPreviousMediaRecordsPreserved=True,allPayloadAndLocalFontHashesVerified=True,corruptArtworkRejectedBeforeWrites=True,wrongFontRejectedBeforeWrites=True,failedWritesRolledBack=True,idempotent=True,newerBoardCodePreserved=True,publicKitHasNoFontBinary=True,windowsZipPickerReviewedButNotExecutedOnLinux=True);print(json.dumps(report));(repo/'tools/corkboard/installer-verification.json').write_text(json.dumps(report,indent=2)+'\n')
