"""Typing/travel updater preserves Pollux water and local edits, backups and rollback."""
from pathlib import Path
import hashlib,json,subprocess,tempfile
repo=Path(__file__).resolve().parents[2];module=(repo/'tools/gratitude-farm/fix-house-return.mjs').as_uri();name='assets/apps/gratitude-farm/farm.js'
with tempfile.TemporaryDirectory()as td:
 for mode in ['complete','complete-new','complete-flow','rollback','conflict']:
  baseline='69e348b2431cf2c9b5bb45efb5fcd5ab9940a43c'if mode in ['complete-flow','rollback','conflict']else'7c4e4ff55873c5cf5ca08ea86b1eacc4d9d84f13'if mode=='complete-new'else'688296a691f154cb93a2a1f0b97e55faa8935a47'
  old=subprocess.check_output(['git','show',baseline+':'+name],cwd=repo)
  root=Path(td)/mode;app=root/name;app.parent.mkdir(parents=True);before=b'\xef\xbb\xbf'+old.replace(b'\n',b'\r\n')+b'\r\n/* Pollux water animation extension stays exactly here. */\r\n'
  if mode=='conflict':before=before.replace(b'function visitFarm(){',b'function localVisitFarm(){')
  app.write_bytes(before);mf=root/'assets/manifest.json';record={'path':name,'bytes':len(before),'sha256':hashlib.sha256(before).hexdigest(),'mime':'text/javascript','polluxNote':'retain'};manifest={'format':'caseys-assets-v1','localMetadata':{'water':True},'assets':[record,{'path':'unrelated','custom':'keep'}]};original=json.dumps(manifest).encode();mf.write_bytes(original)
  sentinel=root/'Caseys-Room-with-Mood-Ring.html';sentinel.write_bytes(b'Keep actual installed HTML.');private=root/'private.txt';private.write_bytes(b'Keep private files.')
  code='import{install}from '+json.dumps(module)+';console.log(JSON.stringify(install(process.argv[1],{failAfterWrites:'+('1'if mode=='rollback'else'Infinity')+'})));'
  def run():return subprocess.run(['node','--input-type=module','-e',code,str(root)],capture_output=True,text=True,cwd=repo)
  result=run()
  if mode.startswith('complete'):
   assert result.returncode==0,result.stderr;after=app.read_bytes();assert after.startswith(b'\xef\xbb\xbf') and after.endswith(b'/* Pollux water animation extension stays exactly here. */\r\n')
   assert b'\n'not in after.replace(b'\r\n',b'');installed=json.loads(mf.read_bytes());r=installed['assets'][0];assert r['sha256']==hashlib.sha256(after).hexdigest() and r['bytes']==len(after) and r['polluxNote']=='retain';assert installed['assets'][1]==manifest['assets'][1] and installed['localMetadata']==manifest['localMetadata']
   backup=next((root/'_migration-backups').glob('*'));assert(backup/name).read_bytes()==before and(backup/'assets/manifest.json').read_bytes()==original
   again=run();assert again.returncode==0 and '"changed":0'in again.stdout,again.stderr
  else:
   assert result.returncode!=0 and app.read_bytes()==before and mf.read_bytes()==original
   if mode=='rollback':assert'Original files restored'in result.stderr
   else:assert not(root/'_migration-backups').exists()
  assert sentinel.read_bytes()==b'Keep actual installed HTML.' and private.read_bytes()==b'Keep private files.'
report={'waterAnimationAndOtherLocalCodePreserved':True,'crlfAndBomRetained':True,'manifestLocalMetadataPreserved':True,'checksumMatchesActualInstalledFile':True,'actualFilesBackedUp':True,'repeatHasNoWrites':True,'failureRollsBack':True,'unknownSnippetStopsBeforeWrites':True,'mainHtmlAndPrivateFilesPreserved':True}
(repo/'tools/gratitude-farm/HOUSE-RETURN-INSTALLER-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
