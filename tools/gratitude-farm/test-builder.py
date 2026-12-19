"""Exercise the public kit with the owner's private ZIPs supplied as command arguments."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess,tempfile,zipfile
repo=Path(__file__).resolve().parents[2];parser=argparse.ArgumentParser()
for name in ['sprites','sound','ui','legacy','expected-html','report-dir']:parser.add_argument('--'+name,type=Path,required=True)
args=parser.parse_args();archives=[args.sprites,args.sound,args.ui,args.legacy];out=args.report_dir.resolve();out.mkdir(parents=True,exist_ok=True);before={str(p):hashlib.sha256(p.read_bytes()).hexdigest()for p in archives};package=repo/'previews/Gratitude-Farm-Cow-Study-Code.zip'
def extract(root):
 with zipfile.ZipFile(package)as z:z.extractall(root)
def build(root,sources):
 module=(root/'tools/gratitude-farm/build-local.mjs').as_uri();script='import{build}from '+json.dumps(module)+';build(process.argv[1],{sources:JSON.parse(process.argv[2]),search:false});'
 return subprocess.run(['node','--input-type=module','-e',script,str(root),json.dumps([str(p.resolve())for p in sources])],capture_output=True,text=True)
def embedded(html):return json.loads(re.search(r'const DATA=(.*?);</script>',html,re.S)[1])
with tempfile.TemporaryDirectory(dir=out)as td:
 root=Path(td)/'standalone';extract(root);sentinel=root/'keep.txt';sentinel.write_text('unrelated local file');r=build(root,archives);assert r.returncode==0,r.stderr
 output=root/'Gratitude-Farm-Cow-Study.html';compiled=output.read_bytes();assert embedded(compiled.decode())==embedded(args.expected_html.read_text()),'Compiled media or native font indices differ.'
 expected_app=(repo/'tools/gratitude-farm/cow-study/app.js').read_text();assert expected_app in compiled.decode();assert sentinel.read_text()=='unrelated local file';assert not(root/'_migration-backups').exists()
 again=build(root,archives);assert again.returncode==0 and output.read_bytes()==compiled and'Already built'in again.stdout
 saved=out/'Gratitude-Farm-Cow-Study.html';saved.write_bytes(compiled)
 other=Path(td)/'existing';extract(other);(other/output.name).write_text('retain this different local document');r=build(other,archives);assert r.returncode!=0 and(other/output.name).read_text()=='retain this different local document'
 missing=Path(td)/'missing';extract(missing);r=build(missing,archives[:3]);assert r.returncode!=0 and'Missing local assets'in r.stderr and not(missing/output.name).exists()
 corrupt=Path(td)/'corrupt';extract(corrupt);bad=Path(td)/'bad-legacy.zip'
 with zipfile.ZipFile(args.legacy)as src,zipfile.ZipFile(bad,'w',compression=zipfile.ZIP_DEFLATED)as dst:
  for n in src.namelist():
   b=src.read(n);dst.writestr(n,b+b'changed'if n=='mockup/assets/cow_a.png'else b)
 r=build(corrupt,archives[:3]+[bad]);assert r.returncode!=0 and'The supplied file differs'in r.stderr and not(corrupt/output.name).exists()
with zipfile.ZipFile(package)as z:
 assert z.testzip()is None;names=z.namelist();assert not any(n.lower().endswith(('.ogg','.wav','.mp4','.gba','.bin'))for n in names);assert len([n for n in names if n.endswith('.png')])==1
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in before.items())
report=dict(compiledDataMatchesReviewedStudyExactly=True,nativeFontPngDecoderMatchesOriginalIndices=True,compiledAppSourceMatchesReviewedStudy=True,repeatBuildSafe=True,differentExistingHtmlRetained=True,missingZipStopsBeforeOutput=True,corruptMediaStopsBeforeOutput=True,sourceArchivesUnchanged=True,noBackupsOrCaseyWrites=True,publicPackageHasNoGameMedia=True,compiledHtmlBytes=len(compiled),compiledHtmlSha256=hashlib.sha256(compiled).hexdigest());(out/'builder-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
