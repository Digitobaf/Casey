from pathlib import Path
import tempfile,subprocess,json,zipfile,hashlib

repo=Path(__file__).resolve().parents[2];base='f47a6893ea8bc38a2463692bbd9bab38ab9101ae'
with tempfile.TemporaryDirectory(prefix='casey-automaton-install-')as folder:
 root=Path(folder);htmlName='Caseys-Room-with-Mood-Ring.html';manifestName='assets/manifest.json'
 before=subprocess.check_output(['git','show',base+':'+htmlName],cwd=repo)+b'\n<!-- Newer installed HTML additions retained. -->\n'
 (root/htmlName).write_bytes(before);(root/'assets').mkdir();manifest=json.loads(subprocess.check_output(['git','show',base+':'+manifestName],cwd=repo));manifest['assets'].append(dict(path='assets/tamascape/audio/pollux-fixture.ogg',mime='audio/ogg',bytes=1,sha256='fixture'));(root/manifestName).write_text(json.dumps(manifest,indent=2)+'\n');oldManifest=(root/manifestName).read_bytes()
 protected={'aim-local/server.mjs':b'NEWER TAVILY SERVER','aim-local/web-search.mjs':b'NEWER WEB SEARCH','aim-local/.env':b'PRIVATE KEY FIXTURE','aim-local/abby-profile.txt':b'PRIVATE ABBY FIXTURE','aim-local/mercer-profile.txt':b'PRIVATE MERCER FIXTURE','assets/apps/tamascape.html':b'NEWER MOONLIT BEDROOM','assets/apps/simpom/player.js':b'NEWER SIMPOM','chat-fixture.json':b'PRIVATE SAVED CHAT'}
 for n,b in protected.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 with zipfile.ZipFile(repo/'previews/Caseys-Room-Automaton.zip')as z:
  assert htmlName not in z.namelist() and'aim-local/server.mjs'not in z.namelist();z.extractall(root)
 config=json.loads((root/'updates/automaton-v1/install.json').read_text())
 for f in config['shared']:p=root/f['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((repo/f['path']).read_bytes())
 cmd=['node',str(root/'tools/automaton/install.mjs'),str(root)]
 def unchanged():
  assert(root/htmlName).read_bytes()==before;assert(root/manifestName).read_bytes()==oldManifest
  for n,b in protected.items():assert(root/n).read_bytes()==b,n
  assert not any((root/f['path']).exists()for f in config['files'])
 f=config['files'][0];p=root/'updates/automaton-v1'/f['path'];good=p.read_bytes();p.write_bytes(good+b'bad');r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode and'Incomplete update'in r.stderr;unchanged();p.write_bytes(good)
 p=root/config['shared'][0]['path'];good=p.read_bytes();p.unlink();r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode and'shared Crystal Ball'in r.stderr;unchanged();p.write_bytes(good)
 p=root/'assets/apps/automaton.js';p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b'NEWER LOCAL AUTOMATON');r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode and'Different Automaton'in r.stderr;assert p.read_bytes()==b'NEWER LOCAL AUTOMATON';p.unlink();unchanged()
 script=f"import {{install}} from {json.dumps((root/'tools/automaton/install.mjs').as_uri())};try{{install({json.dumps(str(root))},{{failAfterWrites:3}});process.exitCode=9;}}catch(e){{if(!e.message.includes('Original files were restored'))throw e;}}"
 r=subprocess.run(['node','--input-type=module','-e',script],capture_output=True,text=True);assert r.returncode==0,r.stderr;unchanged()
 r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0,r.stderr;print(r.stdout)
 text=(root/htmlName).read_text();include=subprocess.check_output(['node','--input-type=module','-e',"import {INCLUDE} from './tools/automaton/install.mjs';process.stdout.write(INCLUDE);"],cwd=repo,text=True)
 assert text.count(include)==1 and text.replace(include,'').encode()==before
 for tag in ['<script id="caseyCrystalProgram">','<style id="caseyCrystalStyles">']:
  closing='</script>'if'script'in tag else'</style>';assert text.split(tag,1)[1].split(closing,1)[0]==before.decode().split(tag,1)[1].split(closing,1)[0]
 m=json.loads((root/manifestName).read_text());assert m['assets'][:len(manifest['assets'])]==manifest['assets'];assert m['references']==manifest['references'];assert m['htmlSha256']==hashlib.sha256((root/htmlName).read_bytes()).hexdigest()
 for n,b in protected.items():assert(root/n).read_bytes()==b,n
 for f in config['shared']+config['files']:assert hashlib.sha256((root/f['path']).read_bytes()).hexdigest()==f['sha256']
 count=len(list((root/'_migration-backups').iterdir()));r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0 and'already installed'in r.stdout;assert len(list((root/'_migration-backups').iterdir()))==count
 app=(root/'assets/apps/automaton.js').read_text();css=(root/'assets/apps/automaton.css').read_text();assert'caseysRoomAutomaton:v1'in app and'caseysRoomCrystalBall:v1'not in app;assert'caseyCrystal'not in app+css and'.crystal-'not in app+css and'CrystalPreview'not in app
 report=dict(packagedInstallPassed=True,noReplacementHtmlOrServerInZip=True,everyOriginalHtmlBytePreserved=True,crystalBallCodeAndStylesUnchanged=True,newerManifestEntriesPreserved=True,tavilyTamaSimPomProfilesAndHistoryUnchanged=True,sharedAssetsUnchanged=True,independentIdsClassesAndStorageKey=True,payloadCorruptionRefused=True,missingSharedAssetRefused=True,newerAutomatonRefused=True,failedWritesRolledBack=True,idempotent=True)
 print(json.dumps(report))
