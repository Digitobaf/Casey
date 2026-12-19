from pathlib import Path
import tempfile,subprocess,json,zipfile
repo=Path(__file__).resolve().parents[2];base='ca20d3ea9748b68aa37ec3d85479a74820f58b33'
with tempfile.TemporaryDirectory(prefix='automaton-cradle-')as folder:
 root=Path(folder);original={n:subprocess.check_output(['git','show',base+':'+n],cwd=repo)+b'\n/* newer unrelated local edit retained */\n'for n in ['assets/apps/automaton.js','assets/apps/automaton.css']}
 protected={'Caseys-Room-with-Mood-Ring.html':b'NEWER LOCAL MAIN HTML','assets/manifest.json':b'UNCHANGED MANIFEST','aim-local/server.mjs':b'NEWER TAVILY','assets/apps/tamascape.html':b'NEWER TAMA','assets/apps/simpom/player.js':b'NEWER SIMPOM','aim-local/.env':b'PRIVATE TEST KEY','chat-test.json':b'SAVED CHAT'}
 for n,b in {**original,**protected}.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 with zipfile.ZipFile(repo/'previews/Caseys-Room-Automaton-Cradle.zip')as z:z.extractall(root)
 cmd=['node',str(root/'tools/automaton-cradle/install.mjs'),str(root)]
 def unchanged():
  for n,b in {**original,**protected}.items():assert(root/n).read_bytes()==b,n
 # A mismatched rim layout refuses the patch before touching any file.
 jp=root/'assets/apps/automaton.js';jp.write_bytes(original['assets/apps/automaton.js'].replace(b'ctx.rect(b.x,b.y+b.height*.38,b.width,b.height*.62)',b'unknownRim()'));r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode and'No files changed'in r.stderr;jp.write_bytes(original['assets/apps/automaton.js']);unchanged()
 script=f"import {{install}} from {json.dumps((root/'tools/automaton-cradle/install.mjs').as_uri())};try{{install({json.dumps(str(root))},{{failAfterWrites:1}});process.exitCode=9;}}catch(e){{if(!e.message.includes('Original files were restored'))throw e;}}";r=subprocess.run(['node','--input-type=module','-e',script],capture_output=True,text=True);assert r.returncode==0,r.stderr;unchanged()
 r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0,r.stderr
 for n,b in protected.items():assert(root/n).read_bytes()==b,n
 for n in original:assert(root/n).read_bytes().replace(b'\n/* newer unrelated local edit retained */\n',b'')==(repo/n).read_bytes(),n
 count=len(list((root/'_migration-backups').iterdir()));r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0 and'already installed'in r.stdout;assert len(list((root/'_migration-backups').iterdir()))==count
 print(json.dumps(dict(packagedInstallPassed=True,newerAutomatonEditsPreserved=True,otherAppsManifestHtmlAndPrivateDataUnchanged=True,unrecognizedCodeRefusedBeforeMutation=True,failedWritesRolledBack=True,idempotent=True)))
