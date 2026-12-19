"""Small integration kit: code, one icon, and hashes for locally reused media."""
from pathlib import Path
import hashlib,json,zipfile,mimetypes
repo=Path(__file__).resolve().parents[2];app=repo/'assets/apps/simpom';payload='updates/simpom-casey-v1/';files={};sha=lambda b:hashlib.sha256(b).hexdigest()
config={'version':'simpom-casey-v1','payload':[],'runtime':[],'media':[]}
for p in sorted(app.iterdir()):
 if not p.is_file():continue
 n=p.relative_to(repo).as_posix();b=p.read_bytes();meta={'path':n,'bytes':len(b),'sha256':sha(b)};config['runtime'].append(meta);config['payload'].append(meta);files[payload+n]=b
for n in ['desktop-program.html','README.txt']:
 b=(repo/'tools/simpom-casey'/n).read_bytes();config['payload'].append({'path':n,'bytes':len(b),'sha256':sha(b)});files[payload+n]=b
source=json.loads((repo/'previews/simpom/assets/manifest.json').read_text())['assets']
for n,meta in sorted(source.items()):
 p=app/n;b=p.read_bytes();assert sha(b)==meta['sha256']and len(b)==meta['bytes'],n
 config['media'].append({'path':'assets/apps/simpom/'+n,'mime':mimetypes.guess_type(n)[0]or'application/octet-stream',**meta,'source':n})
n='assets/images/13248a018e89ed4c982fcdff.png';b=(repo/n).read_bytes();meta={'path':n,'mime':'image/png','bytes':len(b),'sha256':sha(b)};config['media'].append(meta);config['payload'].append(meta);files[payload+n]=b
files[payload+'install.json']=(json.dumps(config,indent=2)+'\n').encode()
for n in ['Apply SimPom to Casey.cmd','tools/simpom-casey/install.mjs']:files[n]=(repo/n).read_bytes()
files['SIMPOM-INSTALL.txt']=(repo/'tools/simpom-casey/README.txt').read_bytes()
out=repo/'previews/Caseys-Room-SimPom-Integration.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for n,b in sorted(files.items()):
  i=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None;assert all(z.read(n)==b for n,b in files.items())
print(json.dumps({'zip':str(out),'bytes':out.stat().st_size,'sha256':sha(out.read_bytes()),'locallyReusedMedia':len(source),'newMedia':1}))
