from pathlib import Path
import hashlib,json,zipfile
repo=Path(__file__).resolve().parents[2];root=repo/'tools/tama-moonlit';config=json.loads((root/'additions.json').read_text());prefix='updates/tama-moonlit-v1/';files={prefix+'additions.json':(root/'additions.json').read_bytes()}
for f in config['media']:
 b=(repo/f['path']).read_bytes();assert len(b)==f['bytes']and hashlib.sha256(b).hexdigest()==f['sha256'];files[prefix+f['path']]=b
for n in ['Apply Tama Moonlit Update.cmd','tools/tama-moonlit/install.mjs','tools/tama-moonlit/POLLUX-HANDOFF.md']:files[n]=(repo/n).read_bytes()
files['TAMA-UPDATE.txt']=(root/'README.txt').read_bytes();out=repo/'previews/Caseys-Room-Tama-Moonlit.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for n,b in sorted(files.items()):
  i=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None;assert all(z.read(n)==b for n,b in files.items())
print(json.dumps({'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'newMedia':len(config['media'])}))
