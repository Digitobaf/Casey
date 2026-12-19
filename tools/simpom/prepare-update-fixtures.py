"""Prepare isolated v7 upgrade fixtures; never use the user's live app as output."""
from pathlib import Path
import argparse,json,subprocess,zipfile,shutil,os
repo=Path(__file__).resolve().parents[2]
a=argparse.ArgumentParser();a.add_argument('--app-dir',required=True,type=Path,help='Complete prior media store (read only)');a.add_argument('--out',required=True,type=Path,help='New empty test directory');a.add_argument('--zip',type=Path,default=repo/'previews/SimPom-UI-Music-Update.zip');a.add_argument('--base',default='14c00994cdf05e52606ba537b88ba15a3812fa7f');args=a.parse_args();work=args.out.resolve()
if work.exists()and any(work.iterdir()):a.error('--out must be new or empty')
(work/'reports').mkdir(parents=True,exist_ok=True);payload=work/'kit'
with zipfile.ZipFile(args.zip)as z:z.extractall(payload)
runtime=json.load(open(payload/'updates/simpom-v9/install.json'))['runtime']
for kind in ['success','unknown','corrupt','rollback']:
 root=work/('install-'+kind);root.mkdir()
 for f in (args.app_dir/'assets').rglob('*'):
  if f.is_file()and f.name!='manifest.json':
   p=root/f.relative_to(args.app_dir);p.parent.mkdir(parents=True,exist_ok=True)
   try:os.link(f,p)
   except OSError:shutil.copy2(f,p)
 for f in payload.rglob('*'):
  if f.is_file():
   rel=f.relative_to(payload);p=root/rel;p.parent.mkdir(parents=True,exist_ok=True)
   if rel.parts[0]=='assets'and p.exists():continue
   shutil.copy2(f,p)
 for item in runtime:
  n=item['path'];result=subprocess.run(['git','show',args.base+':previews/simpom/'+n],cwd=repo,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
  if result.returncode:continue
  p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(result.stdout)
 (root/'style.css').write_bytes(subprocess.check_output(['git','show','748641390eb16d500764775613dd094dcf74dee8:previews/simpom/style.css'],cwd=repo))
 if kind=='unknown':(root/'player.js').write_text('Newer unknown player; preserve me.\n')
 if kind=='corrupt':
  n=next(iter(json.load(open(payload/'updates/simpom-v9/assets/manifest.json'))['assets']));p=root/n;p.unlink();p.write_bytes(b'Corrupt fixture only')
print('Prepared four isolated fixtures. Run test-update-installer.mjs with',work)
