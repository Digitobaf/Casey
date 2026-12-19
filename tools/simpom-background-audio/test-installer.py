from pathlib import Path
import tempfile,subprocess,json,zipfile,hashlib
repo=Path(__file__).resolve().parents[2];base='93e337670e6489433c248b1878f06668d551ff1e';names=['player.js','catalog-music.js','objects.js','behaviors.js'];comment=b'\n// Newer unrelated local edit retained\n';parse=lambda b:json.JSONDecoder().raw_decode(b.decode().split('=',1)[1].lstrip())[0]
with tempfile.TemporaryDirectory(prefix='simpom-background-audio-')as folder:
 root=Path(folder);original={f'assets/apps/simpom/{n}':subprocess.check_output(['git','show',base+':assets/apps/simpom/'+n],cwd=repo)+comment for n in names};manifest=json.loads(subprocess.check_output(['git','show',base+':assets/manifest.json'],cwd=repo));manifest['assets'].append(dict(path='assets/tamascape/audio/pollux-fixture.ogg',sha256='fixture',bytes=1,mime='audio/ogg'));original['assets/manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
 protected={'Caseys-Room-with-Mood-Ring.html':b'NEWER INSTALLED HTML','aim-local/server.mjs':b'NEWER TAVILY SERVER','assets/apps/tamascape.html':b'NEWER TAMA','assets/apps/automaton.js':b'APPROVED AUTOMATON','aim-local/.env':b'PRIVATE TEST ONLY','aim-local/.aim-runtime/simpom-music.json':b'PRIVATE REMEMBERED FOLDER','chat-test.json':b'SAVED CHAT'}
 for n,b in {**original,**protected}.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 with zipfile.ZipFile(repo/'previews/Caseys-Room-SimPom-Background-Audio.zip')as z:z.extractall(root)
 config=json.loads((root/'updates/simpom-background-audio-v1/update.json').read_text());cmd=['node',str(root/'tools/simpom-background-audio/install.mjs'),str(root)];asset=config['media'][0];dest=root/asset['path'];payload=root/'updates/simpom-background-audio-v1'/asset['path'];good=payload.read_bytes()
 def unchanged():
  for n,b in {**original,**protected}.items():assert(root/n).read_bytes()==b,n
  assert not dest.exists()
 payload.write_bytes(good+b'bad');r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode and'Incomplete update'in r.stderr;payload.write_bytes(good);unchanged()
 p=root/'assets/apps/simpom/player.js';p.write_bytes(original['assets/apps/simpom/player.js'].replace(b'gap<1000',b'gap<777'));r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode and'needs reconciliation'in r.stderr;p.write_bytes(original['assets/apps/simpom/player.js']);unchanged()
 script=f"import {{install}} from {json.dumps((root/'tools/simpom-background-audio/install.mjs').as_uri())};try{{install({json.dumps(str(root))},{{failAfterWrites:3}});process.exitCode=9;}}catch(e){{if(!e.message.includes('Original files were restored'))throw e;}}";r=subprocess.run(['node','--input-type=module','-e',script],capture_output=True,text=True);assert r.returncode==0,r.stderr;unchanged()
 r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0,r.stderr
 for n,b in protected.items():assert(root/n).read_bytes()==b,n
 for n in names:
  p='assets/apps/simpom/'+n;assert comment in(root/p).read_bytes();assert(root/p).read_bytes().replace(comment,b'')==(repo/p).read_bytes(),n
 for name in ['objects.js','behaviors.js']:
  before,after=parse(original['assets/apps/simpom/'+name]),parse((root/'assets/apps/simpom'/name).read_bytes());id=config['id']
  if isinstance(before,list):assert[o for o in before if o['id']!=id]==[o for o in after if o['id']!=id]
  else:assert{k:v for k,v in before.items()if k!=id}=={k:v for k,v in after.items()if k!=id}
 afterManifest=json.loads((root/'assets/manifest.json').read_text());assert afterManifest['assets'][:-1]==manifest['assets'];assert{k:v for k,v in afterManifest.items()if k!='assets'}=={k:v for k,v in manifest.items()if k!='assets'};assert dest.read_bytes()==good;assert hashlib.sha256(good).hexdigest()==asset['sha256']
 count=len(list((root/'_migration-backups').iterdir()));r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0 and'already installed'in r.stdout;assert len(list((root/'_migration-backups').iterdir()))==count
 print(json.dumps(dict(packagedInstallPassed=True,newerLocalEditsPreserved=True,onlyWallDataChanged=True,porcinaAndOtherObjectsUnchanged=True,mainHtmlOtherAppsServerPrivateDataAndRememberedFolderUnchanged=True,existingManifestRecordsPreserved=True,exactUploadedMp3Preserved=True,unknownCodeRefusedBeforeMutation=True,corruptPayloadRefused=True,failedWritesRolledBack=True,idempotent=True)))
