from pathlib import Path
import tempfile,subprocess,zipfile,json

repo=Path(__file__).resolve().parents[2];base='c0c0bd05c0b9d45914f5e2d1c0e5d521c37c705b'
with tempfile.TemporaryDirectory(prefix='automaton-display-fix-')as folder:
 root=Path(folder);js='assets/apps/automaton.js';css='assets/apps/automaton.css';original={n:subprocess.check_output(['git','show',base+':'+n],cwd=repo)+b'\n/* newer unrelated local change retained */\n'for n in [js,css]}
 for n,b in original.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 protected={'Caseys-Room-with-Mood-Ring.html':b'NEWER INSTALLED HTML','aim-local/server.mjs':b'NEWER TAVILY','assets/apps/tamascape.html':b'NEWER TAMA','assets/apps/simpom/player.js':b'NEWER SIMPOM','aim-local/.env':b'PRIVATE FIXTURE','aim-local/abby-profile.txt':b'PRIVATE PROFILE','chat-fixture.json':b'SAVED CHAT'}
 for n,b in protected.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 media=json.loads((repo/'tools/automaton/media.json').read_text());asset=media['tent'].lstrip('/');p=root/asset;p.parent.mkdir(parents=True,exist_ok=True);image=(repo/asset).read_bytes();p.write_bytes(image)
 with zipfile.ZipFile(repo/'previews/Caseys-Room-Automaton-Display-Fix.zip')as z:z.extractall(root)
 manifest=json.loads(subprocess.check_output(['git','show',base+':assets/manifest.json'],cwd=repo));manifest['assets'].append(dict(path='assets/tamascape/audio/pollux-fixture.ogg',bytes=1,sha256='fixture',mime='audio/ogg'));manifestPath=root/'assets/manifest.json';manifestPath.write_text(json.dumps(manifest,indent=2)+'\n');manifestBytes=manifestPath.read_bytes();update=json.loads((root/'updates/automaton-render-fix-v1/update.json').read_text())
 cmd=['node',str(root/'tools/automaton-render-fix/install.mjs'),str(root)]
 def unchanged():
  for n,b in {**original,**protected}.items():assert(root/n).read_bytes()==b,n
  assert(root/asset).read_bytes()==image
  assert manifestPath.read_bytes()==manifestBytes
  assert not any((root/f['path']).exists()for f in update['media'])
 p=root/js;p.write_bytes(original[js].replace(b'tent.src=MEDIA.icon;',b'tent.src=customArtwork;'));r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode and'needs reconciliation'in r.stderr;p.write_bytes(original[js]);unchanged()
 script=f"import {{install}} from {json.dumps((root/'tools/automaton-render-fix/install.mjs').as_uri())};try{{install({json.dumps(str(root))},{{failAfterWrites:1}});process.exitCode=9;}}catch(e){{if(!e.message.includes('Original files were restored'))throw e;}}";r=subprocess.run(['node','--input-type=module','-e',script],capture_output=True,text=True);assert r.returncode==0,r.stderr;unchanged()
 r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0,r.stderr;print(r.stdout)
 fixed=(root/js).read_text();restored=fixed;patches=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import {JS_PATCHES} from './tools/automaton-render-fix/install.mjs';process.stdout.write(JSON.stringify(JS_PATCHES));"],cwd=repo))
 for a,b in reversed(patches):assert b in restored;restored=restored.replace(b,a,1)
 import re
 oldMedia=json.loads(re.search(r'^const MEDIA=(\{[^\r\n]+\});$',original[js].decode(),re.M).group(1));restored=restored.replace('"icon":'+json.dumps(update['icon']),'"icon":'+json.dumps(oldMedia['icon'])).replace(',"coin_sound":'+json.dumps(update['coin_sound']),'');assert restored.encode()==original[js]
 cssAppend=subprocess.check_output(['node','--input-type=module','-e',"import {CSS} from './tools/automaton-render-fix/install.mjs';process.stdout.write(CSS);"],cwd=repo);assert(root/css).read_bytes()==original[css]+cssAppend
 for n,b in protected.items():assert(root/n).read_bytes()==b,n
 installed=json.loads(manifestPath.read_text());assert installed['assets'][:len(manifest['assets'])]==manifest['assets'];assert {k:v for k,v in installed.items()if k!='assets'}=={k:v for k,v in manifest.items()if k!='assets'}
 for f in update['media']:assert(root/f['path']).read_bytes()==(repo/f['path']).read_bytes()
 assert(root/asset).read_bytes()==image;count=len(list((root/'_migration-backups').iterdir()));r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0 and'already installed'in r.stdout;assert len(list((root/'_migration-backups').iterdir()))==count
 print(json.dumps(dict(packagedFixPassed=True,onlyTargetedAutomatonChangesApplied=True,newerAutomatonEditsPreserved=True,otherProgramsHtmlAndPrivateDataUnchanged=True,allExistingManifestRecordsPreserved=True,coinIconAndOriginalSoundInstalled=True,existingArtworkUnchanged=True,unfamiliarRenderingCodeRefused=True,failedWritesRolledBack=True,idempotent=True)))
