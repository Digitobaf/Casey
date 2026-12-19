"""Archive actual local Crystal Ball blocks; retain every other HTML/manifest byte and save."""
from pathlib import Path
import json,hashlib,subprocess,tempfile,re
repo=Path(__file__).resolve().parents[1];module=(repo/'tools/retire-crystal-ball.mjs').as_uri();original=subprocess.check_output(['git','show','69e348b2431cf2c9b5bb45efb5fcd5ab9940a43c:Caseys-Room-with-Mood-Ring.html'],cwd=repo)
with tempfile.TemporaryDirectory()as td:
 for mode in ['complete','rollback','duplicate']:
  root=Path(td)/mode;root.mkdir();source=b'\xef\xbb\xbf'+original.replace(b'\n',b'\r\n')+b'\r\n<!-- Pollux local addition stays byte-for-byte. -->\r\n'
  if mode=='duplicate':source+=b'<script id="caseyCrystalProgram">void 0;</script>'
  main=root/'Caseys-Room-with-Mood-Ring.html';main.write_bytes(source);mf=root/'assets/manifest.json';mf.parent.mkdir();manifest={'format':'caseys-assets-v1','htmlSha256':hashlib.sha256(source).hexdigest(),'htmlBytes':len(source),'custom':'retain','assets':[{'path':'shared-font','metadata':'retain'}]};before=json.dumps(manifest).encode();mf.write_bytes(before)
  code='import{install}from '+json.dumps(module)+';console.log(JSON.stringify(install(process.argv[1],{failAfterWrites:'+('3'if mode=='rollback'else'Infinity')+'})));'
  def run():return subprocess.run(['node','--input-type=module','-e',code,str(root)],cwd=repo,capture_output=True,text=True)
  result=run()
  if mode=='complete':
   assert result.returncode==0,result.stderr;after=main.read_bytes();archived=next((root/'archive/crystal-ball').glob('*.html')).read_bytes();expected=source
   for tag,id in [('style','caseyCrystalStyles'),('script','caseyCrystalProgram')]:
    block=re.search(rb'<'+tag.encode()+rb' id="'+id.encode()+rb'">[\s\S]*?</'+tag.encode()+rb'>',source).group();assert block in archived;expected=expected.replace(block,b'')
   expected=expected.replace(b'<!-- Crystal Ball is independent; all existing programs and saved data are unchanged. -->',b'');assert after==expected
   record=json.loads(mf.read_bytes());assert record['assets']==manifest['assets']and record['custom']=='retain'and record['htmlSha256']==hashlib.sha256(after).hexdigest()and record['htmlBytes']==len(after)
   backup=next((root/'_migration-backups').glob('*'));assert(backup/main.name).read_bytes()==source and(backup/'assets/manifest.json').read_bytes()==before
   again=run();assert again.returncode==0 and '"changed":0'in again.stdout,again.stderr
  else:
   assert result.returncode!=0 and main.read_bytes()==source and mf.read_bytes()==before
   assert not list((root/'archive').rglob('*.html'))
   if mode=='rollback':assert'Original files restored'in result.stderr
   else:assert not(root/'_migration-backups').exists()
archive=repo/'archive/crystal-ball/Casey-Crystal-Ball.fragment.html';assert archive.exists()
for tag,id in [('style','caseyCrystalStyles'),('script','caseyCrystalProgram')]:assert re.search(rb'<'+tag.encode()+rb' id="'+id.encode()+rb'">[\s\S]*?</'+tag.encode()+rb'>',original).group()in archive.read_bytes()
report={'actualInstalledCodeArchived':True,'repositoryArchiveRetained':True,'onlyCrystalBlocksRemoved':True,'unrelatedHtmlAndLocalAdditionsPreserved':True,'crlfAndBomPreserved':True,'manifestAssetsAndCustomMetadataPreserved':True,'mainChecksumUpdated':True,'actualOriginalsBackedUp':True,'repeatHasNoWrites':True,'failureRollsBack':True,'duplicateIdsStopBeforeWrites':True}
(repo/'tools/CRYSTAL-ARCHIVE-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
