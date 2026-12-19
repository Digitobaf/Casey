"""Install real integration ZIP over supplied Casey files; protect local files and rollback."""
from pathlib import Path
import argparse,subprocess,zipfile,json,shutil,hashlib,os
parser=argparse.ArgumentParser();parser.add_argument('input_dir',type=Path);parser.add_argument('simpom_dir',type=Path);parser.add_argument('--fixture',type=Path,required=True);args=parser.parse_args();repo=Path(__file__).resolve().parents[2];root=args.fixture.resolve();root.mkdir(parents=True,exist_ok=False);sha=lambda b:hashlib.sha256(b).hexdigest()
for n in ['Caseys-Room-with-Mood-Ring.html','assets/manifest.json','assets/apps/tamascape.html']:
 p=root/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(args.input_dir/n,p)
p=root/'aim-local/asset-server.mjs';p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(subprocess.check_output(['git','show','da3aab2:aim-local/asset-server.mjs'],cwd=repo))
# Existing Casey media is hard-linked only; the installer never edits immutable media.
for a in json.loads((root/'assets/manifest.json').read_text())['assets']:
 p=root/a['path'];p.parent.mkdir(parents=True,exist_ok=True);os.link(repo/a['path'],p)
for n,b in [('aim-local/.env',b'fixture-secret'),('aim-local/abby-profile.txt',b'fixture-private-profile'),('fixture.gba',b'fixture-private-rom')]:p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
private={n:sha((root/n).read_bytes())for n in ['aim-local/.env','aim-local/abby-profile.txt','fixture.gba']}
html=root/'Caseys-Room-with-Mood-Ring.html';html.write_bytes(html.read_bytes().replace(b'</body></html>',b'<!-- newer unrelated local edit -->\n</body></html>'));originalHtml=html.read_bytes();originalManifest=(root/'assets/manifest.json').read_bytes();originalServer=(root/'aim-local/asset-server.mjs').read_bytes()
with zipfile.ZipFile(repo/'previews/Caseys-Room-SimPom-Integration.zip')as z:z.extractall(root)
cmd=['node',str(root/'tools/simpom-casey/install.mjs'),str(root),str(args.simpom_dir.resolve())]
# Bad payload is refused before media or app code writes.
p=root/'updates/simpom-casey-v1/assets/apps/simpom/player.js';good=p.read_bytes();p.write_bytes(good+b'bad');r=subprocess.run(cmd,text=True,capture_output=True);assert r.returncode and 'checksum' in r.stderr;assert html.read_bytes()==originalHtml;p.write_bytes(good)
# Unknown installed app code must not be overwritten.
p=root/'assets/apps/simpom/player.js';p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b'newer app');r=subprocess.run(cmd,text=True,capture_output=True);assert r.returncode and 'Newer installed app code' in r.stderr;assert html.read_bytes()==originalHtml;p.unlink()
# Simulated code-copy failure must restore all earlier files.
module=(root/'tools/simpom-casey/install.mjs').as_uri();script=f"import {{install}} from {json.dumps(module)};try{{install({json.dumps(str(root))},{{sourcePath:{json.dumps(str(args.simpom_dir.resolve()))},failAfterWrites:2}});process.exitCode=9;}}catch(e){{if(!e.message.includes('Original app code was restored'))throw e;console.log('Rollback passed');}}"
r=subprocess.run(['node','--input-type=module','-e',script],text=True,capture_output=True);assert r.returncode==0,r.stderr;assert html.read_bytes()==originalHtml and(root/'assets/manifest.json').read_bytes()==originalManifest and(root/'aim-local/asset-server.mjs').read_bytes()==originalServer
r=subprocess.run(cmd,text=True,capture_output=True);assert r.returncode==0,r.stderr;print(r.stdout);updated=html.read_bytes();start=updated.index(b'<!-- BEGIN CASEY SIMPOM PROGRAM v1 -->');end=updated.index(b'<!-- END CASEY SIMPOM PROGRAM -->')+len(b'<!-- END CASEY SIMPOM PROGRAM -->\n');assert updated[:start]+updated[end:]==originalHtml
assert(root/'assets/apps/tamascape.html').read_bytes()==(args.input_dir/'assets/apps/tamascape.html').read_bytes()
for n,h in private.items():assert sha((root/n).read_bytes())==h
manifest=json.loads((root/'assets/manifest.json').read_text());assert manifest['htmlSha256']==sha(updated);assert len(manifest['assets'])==3029;assert not any('source'in a or'copyFrom'in a for a in manifest['assets'])
for a in manifest['assets']:assert sha((root/a['path']).read_bytes())==a['sha256']
backups=list((root/'_migration-backups').glob('simpom-casey-*'));count=len(backups);assert any((p/'Caseys-Room-with-Mood-Ring.html').read_bytes()==originalHtml for p in backups)
# No source folder is needed for a repeated install after media has been copied.
r=subprocess.run(cmd[:-1],text=True,capture_output=True);assert r.returncode==0 and'already integrated'in r.stdout,r.stderr;assert len(list((root/'_migration-backups').glob('simpom-casey-*')))==count
report={'uploadedAndNewerLocalHtmlPreserved':True,'payloadCorruptionRefused':True,'newerRuntimeRefused':True,'copyFailureRollsBackCode':True,'localSimPomMediaCopiedAndVerified':2697,'allCaseyMediaVerified':3029,'manifestHasNoLocalSourcePaths':True,'tamascapeUnchanged':True,'privateFixturesUnchanged':True,'priorCodeBackedUp':True,'repeatWithoutSourceIsIdempotent':True};(root.parent/'installer-checks.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
