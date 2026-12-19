"""Verify the incremental helper update while preserving newer local/private files."""
from pathlib import Path
import argparse,subprocess,zipfile,json,shutil,os,hashlib
parser=argparse.ArgumentParser();parser.add_argument('--fixture',type=Path,required=True);parser.add_argument('--music-folder',type=Path,required=True);args=parser.parse_args();repo=Path(__file__).resolve().parents[2];root=args.fixture.resolve();root.mkdir(parents=True,exist_ok=False);sha=lambda b:hashlib.sha256(b).hexdigest()
for n in ['aim-local/server.mjs','assets/apps/simpom/catalog-music.js']:
 p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(subprocess.check_output(['git','show','ae105e0194b8102567acfcc30ddf48ef62bab786:'+n],cwd=repo))
for p in (repo/'aim-local').glob('*.mjs'):
 if p.name in ['server.mjs','simpom-music.mjs']or p.name.endswith('.test.mjs'):continue
 shutil.copy2(p,root/'aim-local'/p.name)
shutil.copy2(repo/'aim-local/package.json',root/'aim-local/package.json');(root/'aim-local/node_modules').symlink_to((repo/'aim-local/node_modules').resolve(),target_is_directory=True)
manifest=json.loads((repo/'assets/manifest.json').read_text())
for n in ['Caseys-Room-with-Mood-Ring.html','assets/manifest.json','assets/runtime/asset-loader.js']+manifest['apps']+[a['path']for a in manifest['assets']]:
 p=root/n
 if p.exists():continue
 p.parent.mkdir(parents=True,exist_ok=True);os.link(repo/n,p)
p=root/'aim-local/server.mjs';p.write_bytes(p.read_bytes()+b'\n/* newer unrelated local chat edit */\n');originalServer=p.read_bytes();oldMusic=(root/'assets/apps/simpom/catalog-music.js').read_bytes()
private={'aim-local/.env':b'PRIVATE-FIXTURE-ONLY','aim-local/abby-profile.txt':b'PRIVATE-ABBY-FIXTURE','aim-local/mercer-profile.txt':b'PRIVATE-MERCER-FIXTURE','fixture.gba':b'PRIVATE-ROM-FIXTURE','aim-local/.aim-runtime/simpom-music.json':(json.dumps({'version':1,'folder':str(args.music_folder.resolve())})+'\n').encode()}
for n,b in private.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
protected={n:sha((root/n).read_bytes())for n in list(private)+['Caseys-Room-with-Mood-Ring.html','assets/manifest.json','assets/apps/tamascape.html','assets/apps/simpom/player.js','assets/apps/simpom/game-panel-controls.js','assets/apps/simpom/casey-widget.css']}
with zipfile.ZipFile(repo/'previews/Caseys-Room-SimPom-Remember-Music.zip')as z:z.extractall(root)
cmd=['node',str(root/'tools/simpom-remember/install.mjs'),str(root)]
p=root/'updates/simpom-remember-v1/aim-local/simpom-music.mjs';good=p.read_bytes();p.write_bytes(good+b'corrupt');r=subprocess.run(cmd,text=True,capture_output=True);assert r.returncode and'Incomplete update'in r.stderr;p.write_bytes(good);assert(root/'aim-local/server.mjs').read_bytes()==originalServer
p=root/'assets/apps/simpom/catalog-music.js';p.write_bytes(oldMusic+b'\n/* newer local playlist edit */');r=subprocess.run(cmd,text=True,capture_output=True);assert r.returncode and'Newer installed music code'in r.stderr;assert not(root/'aim-local/simpom-music.mjs').exists();p.write_bytes(oldMusic)
p=root/'aim-local/server.mjs';p.write_bytes(originalServer.replace(b'const expected=Buffer.from(token);',b'const renamedExpected=Buffer.from(token);'));r=subprocess.run(cmd,text=True,capture_output=True);assert r.returncode and'cannot safely merge'in r.stderr;assert(root/'assets/apps/simpom/catalog-music.js').read_bytes()==oldMusic;p.write_bytes(originalServer)
module=(root/'tools/simpom-remember/install.mjs').as_uri();script=f"import {{install}} from {json.dumps(module)};try{{install({json.dumps(str(root))},{{failAfterWrites:2}});process.exitCode=9;}}catch(e){{if(!e.message.includes('Original app code was restored'))throw e;}}";r=subprocess.run(['node','--input-type=module','-e',script],text=True,capture_output=True);assert r.returncode==0,r.stderr;assert(root/'aim-local/server.mjs').read_bytes()==originalServer and(root/'assets/apps/simpom/catalog-music.js').read_bytes()==oldMusic and not(root/'aim-local/simpom-music.mjs').exists()
r=subprocess.run(cmd,text=True,capture_output=True);assert r.returncode==0,r.stderr;print(r.stdout);installed=(root/'aim-local/server.mjs').read_text();config=json.loads((root/'updates/simpom-remember-v1/install.json').read_text())
for p in config['serverPatches']:installed=installed.replace(p['after'],p['before'])
assert installed.encode()==originalServer
for n,h in protected.items():assert sha((root/n).read_bytes())==h,n
for f in config['runtime']:assert sha((root/f['path']).read_bytes())==f['sha256']
backups=len(list((root/'_migration-backups').glob('simpom-remember-*')));r=subprocess.run(cmd,text=True,capture_output=True);assert r.returncode==0 and'already installed'in r.stdout;assert len(list((root/'_migration-backups').glob('simpom-remember-*')))==backups
report={'payloadCorruptionRefused':True,'newerMusicModuleRefused':True,'unknownServerBindingsRefused':True,'failedWritesRolledBack':True,'newerUnrelatedServerCodePreserved':True,'privateProfilesKeysRomAndSavedFolderUnchanged':True,'mainManifestTamaPlayerAndControlsUnchanged':True,'runtimeHashesMatch':True,'repeatedInstallIsIdempotent':True};(root.parent/'installer-checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
