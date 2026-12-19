from pathlib import Path
import argparse,hashlib,json,zipfile,subprocess
repo=Path(__file__).resolve().parents[2];here=Path(__file__).resolve().parent
parser=argparse.ArgumentParser();parser.add_argument('--development',type=Path,help='Local incomplete-assets test kit only');args=parser.parse_args()
app=json.loads((repo/'assets/apps/corkboard.json').read_text())
if not args.development:assert app['board'] and len(app['decorations'])>=45,'Final board artwork and all approved decoration sources must be present before publishing.'
files=[]
for p in ['assets/apps/corkboard.js','assets/apps/corkboard.css','assets/apps/corkboard.json']:
 b=(repo/p).read_bytes();files.append(dict(path=p,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),allowed=[hashlib.sha256(subprocess.check_output(['git','show','d3a3234b744403d98463a1bd56e5e31b957efd8e:'+p],cwd=repo)).hexdigest()]))
media=json.loads((here/'media.json').read_text());font=json.loads((here/'local-font.json').read_text());loader=(here/'loader.js').read_bytes();config=dict(files=files,media=media,font=font,loaderSha256=hashlib.sha256(loader).hexdigest());(here/'install.json').write_text(json.dumps(config,indent=2)+'\n')
payload={p:(repo/p).read_bytes()for p in ['Add Cork Board to Casey.cmd','tools/corkboard/install.mjs']};payload['CORK-BOARD.txt']=(here/'README.txt').read_bytes();payload['updates/corkboard-v1/loader.js']=loader;payload['updates/corkboard-v1/install.json']=(here/'install.json').read_bytes()
for f in files+media:
 b=(repo/f['path']).read_bytes();assert len(b)==f['bytes']and hashlib.sha256(b).hexdigest()==f['sha256'];payload['updates/corkboard-v1/'+f['path']]=b
out=args.development.resolve()if args.development else repo/'previews/Caseys-Room-Cork-Board.zip';out.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(out,'w')as z:
 for n,b in sorted(payload.items()):
  i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None and all(z.read(n)==b for n,b in payload.items());assert not any(n.endswith(('.ttf','.otf','.env','.html'))for n in z.namelist())
print(json.dumps(dict(path=str(out),bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),fontBinaryIncluded=False,finalAssetsComplete=bool(app['board'])and len(app['decorations'])>=45)))
