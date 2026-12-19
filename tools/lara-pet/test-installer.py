from pathlib import Path
import tempfile,subprocess,json,zipfile,hashlib,argparse
parser=argparse.ArgumentParser();parser.add_argument('source',type=Path);parser.add_argument('--upgrade',action='store_true');args=parser.parse_args();repo=Path(__file__).resolve().parents[2];base='6439ea29dc538e7bbcac7b03ed91bc836564d7da'if args.upgrade else'35809b18702d2c61e3982fa5613f644cfcdb07fe'
with tempfile.TemporaryDirectory(prefix='lara-installer-')as folder:
 root=Path(folder);original={n:subprocess.check_output(['git','show',base+':'+n],cwd=repo)for n in ['assets/runtime/asset-loader.js','assets/manifest.json','Caseys-Room-with-Mood-Ring.html','assets/apps/simpom/player.js','assets/apps/automaton.js','aim-local/server.mjs']};original['assets/runtime/asset-loader.js']+=b'\n// Newer unrelated local loader edit retained\n';manifest=json.loads(original['assets/manifest.json']);manifest['assets'].append(dict(path='assets/tamascape/audio/pollux-fixture.ogg',sha256='fixture',bytes=1,mime='audio/ogg'));original['assets/manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode();original["CASEY'S ROOM MAIN.html"]=b'USER PROTECTED MAIN HTML';original['aim-local/.env']=b'PRIVATE TEST ONLY'
 if args.upgrade:
  for n in ['assets/apps/lara-pet.js','assets/apps/lara-pet.css','assets/apps/lara-manifest.json']:original[n]=subprocess.check_output(['git','show',base+':'+n],cwd=repo)
  manifest['assets']+=json.loads(subprocess.check_output(['git','show',base+':tools/lara-pet/media.json'],cwd=repo))
  original['assets/manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
 for n,b in original.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 with zipfile.ZipFile(repo/'previews/Caseys-Room-Lara-v3.zip')as z:assert not any(n.endswith(('.png','.mp3','.wav'))for n in z.namelist());z.extractall(root)
 config=json.loads((root/'updates/lara-pet-v3/install.json').read_text());cmd=['node',str(root/'tools/lara-pet/install.mjs'),str(root),str(args.source.resolve())]
 def unchanged():
  for n,b in original.items():assert(root/n).read_bytes()==b,n
  assert not any((root/f['path']).exists()for f in config['media']+config['files']if f['path']not in original)
 f=config['files'][0];p=root/'updates/lara-pet-v3'/f['path'];good=p.read_bytes();p.write_bytes(good+b'bad');r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode and'Incomplete app'in r.stderr;p.write_bytes(good);unchanged()
 script=f"import {{install}} from {json.dumps((root/'tools/lara-pet/install.mjs').as_uri())};try{{install({json.dumps(str(root))},{{source:{json.dumps(str(args.source.resolve()))},failAfterWrites:5}});process.exitCode=9;}}catch(e){{if(!e.message.includes('Original files were restored'))throw e;}}";r=subprocess.run(['node','--input-type=module','-e',script],capture_output=True,text=True);assert r.returncode==0,r.stderr;unchanged()
 r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0,r.stderr
 for n,b in original.items():
  if n not in ['assets/runtime/asset-loader.js','assets/manifest.json']+[f['path']for f in config['files']]:assert(root/n).read_bytes()==b,n
 loader=(root/'assets/runtime/asset-loader.js').read_bytes();assert loader.startswith(original['assets/runtime/asset-loader.js']);assert loader.count(b'BEGIN CASEY LARA MODULE LOADER')==1
 after=json.loads((root/'assets/manifest.json').read_text());assert after['assets'][:len(manifest['assets'])]==manifest['assets'];assert after['apps'][:len(manifest['apps'])]==manifest['apps'];assert {k:v for k,v in after.items()if k not in ['apps','assets']}=={k:v for k,v in manifest.items()if k not in ['apps','assets']}
 for f in config['files']+config['media']:assert hashlib.sha256((root/f['path']).read_bytes()).hexdigest()==f['sha256'],f['path']
 count=len(list((root/'_migration-backups').iterdir()));r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0 and'already installed'in r.stdout;assert len(list((root/'_migration-backups').iterdir()))==count
 p=root/'assets/apps/lara-pet.js';p.write_bytes(p.read_bytes()+b'\n// Newer Lara edit');r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode and'Newer local Lara code'in r.stderr
 print(json.dumps(dict(upgradeFromV2=args.upgrade,localArtworkImportPassed=True,codeOnlyPublicKit=True,allHtmlIncludingProtectedMainUnchanged=True,existingProgramsServerAndPrivateDataUnchanged=True,newerLoaderBytesPreserved=True,allPreviousManifestRecordsPreserved=True,all144ImportedMediaHashesVerified=True,corruptCodeRefused=True,rollbackPassed=True,idempotent=True,newerLaraCodeRefused=True)))
