"""Verify additive farm installation, exact local media, backups, idempotence and rollback."""
from pathlib import Path
import hashlib,json,subprocess,tempfile
repo=Path(__file__).resolve().parents[2];base='6f70847';module=(repo/'tools/gratitude-farm/install-casey.mjs').as_uri();sources=['/workspace/gratitude-day-sequence/preview/Gratitude-Farm.html','/workspace/attachments/06991566-8a08-4b1e-aa55-d3c589d70a98/gfarm_part3_ui.zip'];spec=json.loads((repo/'tools/gratitude-farm/casey/install.json').read_text());report={}
with tempfile.TemporaryDirectory()as td:
 for mode in ['complete','rollback','missing']:
  root=Path(td)/mode;before={}
  for name in ['assets/runtime/asset-loader.js','aim-local/asset-server.mjs','assets/manifest.json']:
   p=root/name;p.parent.mkdir(parents=True,exist_ok=True);b=subprocess.check_output(['git','show',base+':'+name],cwd=repo)
   if name.endswith('.mjs')or name.endswith('.js'):b+=b'\n/* preserve local extensions */\n'
   p.write_bytes(b);before[name]=b
  sentinel=root/'Caseys-Room-with-Mood-Ring.html';sentinel.write_text('Retain the actual installed HTML.');(root/'private.txt').write_text('Retain private files.')
  source_files=sources if mode!='missing'else[]
  code='import{install}from '+json.dumps(module)+';console.log(JSON.stringify(install(process.argv[1],{sourceFiles:'+json.dumps(source_files)+',sourceDirs:[],failAfterWrites:'+('1'if mode=='rollback'else'Infinity')+'})));'
  r=subprocess.run(['node','--input-type=module','-e',code,str(root)],cwd=repo,capture_output=True,text=True)
  if mode=='missing':
   # The kit root may supply generated artwork, but cannot supply original game video.
   assert r.returncode!=0,(r.stdout,r.stderr)
  elif mode=='rollback':assert r.returncode!=0 and 'Original files restored'in r.stderr,r.stderr
  else:
   assert r.returncode==0,r.stderr
   for record in spec['files']+spec['media']:
    b=(root/record['path']).read_bytes();assert len(b)==record['bytes'] and hashlib.sha256(b).hexdigest()==record['sha256']
   loader=(root/'assets/runtime/asset-loader.js').read_bytes();assert loader.startswith(before['assets/runtime/asset-loader.js']) and loader.count(b'BEGIN CASEY GRATITUDE FARM MODULE LOADER')==1
   server=(root/'aim-local/asset-server.mjs').read_bytes();assert b"'.bin':'application/octet-stream'"in server and server.endswith(b'/* preserve local extensions */\n')
   backups=list((root/'_migration-backups').glob('gratitude-farm-*'));assert len(backups)==1
   for name,b in before.items():assert(backups[0]/name).read_bytes()==b
   again=subprocess.run(['node','--input-type=module','-e',code,str(root)],cwd=repo,capture_output=True,text=True);assert again.returncode==0 and '"changed":0'in again.stdout,again.stderr
  if mode in ['rollback','missing']:
   for name,b in before.items():assert(root/name).read_bytes()==b
   assert not list((root/'assets/gratitude-farm').rglob('*.*'))
  assert sentinel.read_text()=='Retain the actual installed HTML.' and(root/'private.txt').read_text()=='Retain private files.'
report={'allMediaImportedLocallyWithExactHashes':True,'mainHtmlPrivateFilesAndLocalExtensionsPreserved':True,'loaderAppendOnly':True,'binaryTypeAddedSelectively':True,'actualPriorFilesBackedUp':True,'repeatedInstallHasNoWrites':True,'missingMediaMakesNoChanges':True,'failedInstallRollsBack':True}
(repo/'tools/gratitude-farm/CASEY-INSTALLER-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
