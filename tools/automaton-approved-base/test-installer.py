from pathlib import Path
import tempfile,subprocess,json,zipfile

repo=Path(__file__).resolve().parents[2]
for base in ['ca20d3ea9748b68aa37ec3d85479a74820f58b33','26aaae9c2ee400cc998031d03cfdd7d8bc3d9726']:
 with tempfile.TemporaryDirectory(prefix='automaton-approved-base-')as folder:
  root=Path(folder);original={n:subprocess.check_output(['git','show',base+':'+n],cwd=repo)+b'\n/* newer unrelated local edit retained */\n'for n in ['assets/apps/automaton.js','assets/apps/automaton.css']}
  for n,b in original.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  protected={'Caseys-Room-with-Mood-Ring.html':b'NEWER LOCAL MAIN HTML','aim-local/server.mjs':b'NEWER TAVILY','assets/apps/tamascape.html':b'NEWER TAMA','assets/apps/simpom/player.js':b'NEWER SIMPOM','aim-local/.env':b'PRIVATE TEST KEY','chat-test.json':b'SAVED CHAT'}
  for n,b in protected.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  manifest=json.loads(subprocess.check_output(['git','show',base+':assets/manifest.json'],cwd=repo));manifest['assets'].append(dict(path='assets/tamascape/audio/pollux-fixture.ogg',bytes=1,sha256='fixture',mime='audio/ogg'));mp=root/'assets/manifest.json';mp.write_text(json.dumps(manifest,indent=2)+'\n');beforeManifest=mp.read_bytes()
  media=json.loads((repo/'tools/automaton/media.json').read_text())
  for name in ['tent','poster','head_atlas','coin_atlas','ball']:
   n=media[name].lstrip('/');p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((repo/n).read_bytes())
  with zipfile.ZipFile(repo/'previews/Caseys-Room-Automaton-Approved-Base.zip')as z:z.extractall(root)
  config=json.loads((root/'updates/automaton-approved-base-v1/update.json').read_text());cmd=['node',str(root/'tools/automaton-approved-base/install.mjs'),str(root)]
  def unchanged():
   for n,b in {**original,**protected}.items():assert(root/n).read_bytes()==b,n
   assert mp.read_bytes()==beforeManifest
   assert not any((root/f['path']).exists()for f in config['media'])
  asset=root/'updates/automaton-approved-base-v1'/config['media'][-1]['path'];good=asset.read_bytes();asset.write_bytes(good+b'bad');r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode and'Incomplete update'in r.stderr;asset.write_bytes(good);unchanged()
  script=f"import {{install}} from {json.dumps((root/'tools/automaton-approved-base/install.mjs').as_uri())};try{{install({json.dumps(str(root))},{{failAfterWrites:2}});process.exitCode=9;}}catch(e){{if(!e.message.includes('Original files were restored'))throw e;}}";r=subprocess.run(['node','--input-type=module','-e',script],capture_output=True,text=True);assert r.returncode==0,r.stderr;unchanged()
  r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0,r.stderr
  for n,b in protected.items():assert(root/n).read_bytes()==b,n
  for n in original:
   assert b'newer unrelated local edit retained'in(root/n).read_bytes()
   assert(root/n).read_bytes().replace(b'\n/* newer unrelated local edit retained */\n',b'')==(repo/n).read_bytes(),n
  m=json.loads(mp.read_text());assert m['assets'][:len(manifest['assets'])]==manifest['assets'];assert{k:v for k,v in m.items()if k!='assets'}=={k:v for k,v in manifest.items()if k!='assets'}
  for f in config['media']:assert(root/f['path']).read_bytes()==(repo/f['path']).read_bytes()
  count=len(list((root/'_migration-backups').iterdir()));r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0 and'already installed'in r.stdout;assert len(list((root/'_migration-backups').iterdir()))==count
  print(json.dumps(dict(base=base,packagedCumulativeInstallPassed=True,newerAutomatonEditsPreserved=True,otherAppsHtmlAndPrivateDataUnchanged=True,allExistingManifestRecordsPreserved=True,corruptPayloadRefused=True,failedWritesRolledBack=True,idempotent=True)))
