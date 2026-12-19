from pathlib import Path
from zipfile import ZipFile
import tempfile,json,hashlib,subprocess
repo=Path(__file__).resolve().parents[1];base='69e348b2431cf2c9b5bb45efb5fcd5ab9940a43c'
with tempfile.TemporaryDirectory()as td:
 root=Path(td)
 with ZipFile(repo/'previews/Caseys-Room-House-and-Crystal-Archive.zip')as z:
  assert z.testzip()is None and all(not n.startswith('assets/')and n!='Caseys-Room-with-Mood-Ring.html'for n in z.namelist());z.extractall(root)
 main=root/'Caseys-Room-with-Mood-Ring.html';original=subprocess.check_output(['git','show',base+':'+main.name],cwd=repo)+b'\n<!-- retain this current local Casey addition -->\n';main.write_bytes(original)
 name='assets/apps/gratitude-farm/farm.js';app=root/name;app.parent.mkdir(parents=True);old=subprocess.check_output(['git','show',base+':'+name],cwd=repo)+b'\n/* retain local water adjustment */\n';app.write_bytes(old)
 mf=root/'assets/manifest.json';manifest={'format':'caseys-assets-v1','custom':'retain','assets':[{'path':name,'bytes':len(old),'sha256':hashlib.sha256(old).hexdigest(),'mime':'text/javascript','customRecord':'retain'},{'path':'other-app','custom':'retain'}]};mf.write_text(json.dumps(manifest));(root/'private.txt').write_text('Keep private files.')
 command=['node',str(root/'tools/apply-casey-house-archive.mjs')]
 first=subprocess.run(command,cwd=root,capture_output=True,text=True);assert first.returncode==0,first.stderr;assert'caseyCrystalProgram'not in main.read_text()and main.read_bytes().endswith(b'<!-- retain this current local Casey addition -->\n');assert app.read_bytes().endswith(b'/* retain local water adjustment */\n')and b'let farmReturn=null'in app.read_bytes()
 archive=next((root/'archive/crystal-ball').glob('*.fragment.html'));assert b'caseyCrystalProgram'in archive.read_bytes();installed=json.loads(mf.read_text());assert installed['custom']=='retain'and installed['assets'][1]==manifest['assets'][1]and installed['assets'][0]['customRecord']=='retain';assert installed['htmlSha256']==hashlib.sha256(main.read_bytes()).hexdigest()and installed['assets'][0]['sha256']==hashlib.sha256(app.read_bytes()).hexdigest();assert(root/'private.txt').read_text()=='Keep private files.'
 files={str(p.relative_to(root)):p.read_bytes()for p in root.rglob('*')if p.is_file()};again=subprocess.run(command,cwd=root,capture_output=True,text=True);assert again.returncode==0 and again.stdout.count('"changed":0')==2,again.stderr;assert files=={str(p.relative_to(root)):p.read_bytes()for p in root.rglob('*')if p.is_file()}
report={'extractedZipRunsWithoutExternalPayloads':True,'farmhouseRepairAndRetirementApplied':True,'actualCrystalCodeArchived':True,'localHtmlWaterCodePrivateFilesAndMetadataPreserved':True,'installedChecksumsMatchActualFiles':True,'repeatDoesNotWrite':True,'noReplacementMainOrAssetsInZip':True}
(repo/'tools/HOUSE-ARCHIVE-PACKAGE-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
