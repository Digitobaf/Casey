"""Pistol-only updater: scope, imports, conflicts, rollback and repeat installation."""
from pathlib import Path
import tempfile,subprocess,json,zipfile,hashlib,copy,argparse
repo=Path(__file__).resolve().parents[2];base='8ccfc84d0c89413fd1a6c7f788fa45114e3ac028';parser=argparse.ArgumentParser();parser.add_argument('handoff',type=Path);handoff=parser.parse_args().handoff
with tempfile.TemporaryDirectory(prefix='lara-pistol-check-')as temp:
 root=Path(temp)/'casey';source=Path(temp)/'source';source.mkdir()
 with zipfile.ZipFile(handoff)as z:
  for n in z.namelist():
   if n.startswith('sounds/mp3/')and n.endswith('.mp3'):p=source/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(n))
 original={n:subprocess.check_output(['git','show',base+':'+n],cwd=repo)for n in ['assets/apps/lara-manifest.json','assets/manifest.json','assets/apps/lara-pet.js','assets/apps/lara-pet.css','assets/runtime/asset-loader.js','Caseys-Room-with-Mood-Ring.html','assets/apps/automaton.js','assets/apps/simpom/player.js','assets/apps/tamascape.html','aim-local/server.mjs']}
 app=json.loads(original['assets/apps/lara-manifest.json']);app['newerLocalMetadata']={'keep':'local'};app['moves']['pickup']['description']+=' [local change retained]';original['assets/apps/lara-manifest.json']=(json.dumps(app,indent=1)+'\n').encode()
 shared=json.loads(original['assets/manifest.json']);shared['assets'].append(dict(path='assets/tamascape/audio/newer-local.ogg',bytes=12,sha256='local',mime='audio/ogg'));original['assets/manifest.json']=(json.dumps(shared,indent=2)+'\n').encode();original["CASEY'S ROOM MAIN.html"]=b'PROTECTED MAIN';original['aim-local/.env']=b'PRIVATE TEST SENTINEL'
 for n,b in original.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 with zipfile.ZipFile(repo/'previews/Caseys-Room-Lara-Pistol-Sounds.zip')as z:assert not any(n.endswith(('.mp3','.png','.html'))for n in z.namelist());z.extractall(root)
 config=json.loads((root/'updates/lara-pistol-sounds-v1/patch.json').read_text());cmd=['node',str(root/'tools/lara-pistol-sounds/install.mjs'),str(root),str(source)]
 def unchanged():
  for n,b in original.items():assert(root/n).read_bytes()==b,n
  assert not any((root/f['path']).exists()for f in config['media'])
 # A corrupt source must be rejected before any mutation.
 clip=source/config['media'][0]['source'];good=clip.read_bytes();clip.write_bytes(good+b'corrupt');r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode and'The clip differs'in r.stderr;unchanged();clip.write_bytes(good)
 # A conflicting custom pistol cue is preserved for reconciliation.
 app_path=root/'assets/apps/lara-manifest.json';bad=copy.deepcopy(app);bad['moves']['pistols_draw']['views']['front']['parts'][0]['sounds']=[dict(frame=6,name='LOCAL',files=['/local.mp3'])];app_path.write_text(json.dumps(bad));r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode and'Custom pistol sounds'in r.stderr;assert json.loads(app_path.read_text())==bad;app_path.write_bytes(original['assets/apps/lara-manifest.json']);unchanged()
 # Failure after new audio and app metadata writes restores every original byte.
 code=f"import {{install}} from {json.dumps((root/'tools/lara-pistol-sounds/install.mjs').as_uri())};try{{install({json.dumps(str(root))},{{source:{json.dumps(str(source))},failAfterWrites:4}});process.exitCode=9}}catch(e){{if(!e.message.includes('Original files were restored'))throw e}}"
 r=subprocess.run(['node','--input-type=module','-e',code],capture_output=True,text=True);assert r.returncode==0,r.stderr;unchanged()
 r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0,r.stderr
 after=json.loads(app_path.read_text());stripped=copy.deepcopy(after)
 for patch in config['patches']:
  p=stripped['moves'][patch['move']]['views'][patch['view']]['parts'][0];assert p['sounds']==patch['sounds'];p['sounds']=app['moves'][patch['move']]['views'][patch['view']]['parts'][0]['sounds']
 assert stripped==app
 updated_shared=json.loads((root/'assets/manifest.json').read_text());assert updated_shared['assets'][:len(shared['assets'])]==shared['assets'];assert len(updated_shared['assets'])==len(shared['assets'])+3;updated_shared['assets']=shared['assets'];assert updated_shared==shared
 for n,b in original.items():
  if n not in ['assets/apps/lara-manifest.json','assets/manifest.json']:assert(root/n).read_bytes()==b,n
 for f in config['media']:assert hashlib.sha256((root/f['path']).read_bytes()).hexdigest()==f['sha256']
 backups=len(list((root/'_migration-backups').iterdir()));snapshot={n:(root/n).read_bytes()for n in original};r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0 and'already installed'in r.stdout;assert len(list((root/'_migration-backups').iterdir()))==backups;assert all((root/n).read_bytes()==b for n,b in snapshot.items())
 report=dict(onlyNinePistolSoundArraysChanged=True,newerLocalLaraMetadataPreserved=True,allOtherProgramsHtmlRuntimeAndPrivateFilesByteIdentical=True,threeClipsHashVerified=True,allPreviousMediaRecordsAndOtherManifestFieldsPreserved=True,corruptSourceRejectedBeforeWrites=True,customPistolCuesPreserved=True,failedWritesRolledBack=True,idempotent=True,publicKitContainsNoGameAudio=True,windowsZipPickerReviewedButNotExecutedOnLinux=True)
 (repo/'tools/lara-pistol-sounds/installer-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
