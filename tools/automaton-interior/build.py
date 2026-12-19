from pathlib import Path
import hashlib,json,zipfile
repo=Path(__file__).resolve().parents[2];here=Path(__file__).resolve().parent
files={n:(repo/n).read_bytes()for n in ['Fix Automaton Interior.cmd','tools/automaton-interior/install.mjs','tools/automaton-interior/patch.mjs','tools/automaton-render-fix/install.mjs']};files['AUTOMATON-INTERIOR.txt']=(here/'README.txt').read_bytes();files['updates/automaton-interior-v1/update.json']=(here/'update.json').read_bytes();config=json.loads((here/'update.json').read_text())
for f in config['media']:
 b=(repo/f['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==f['sha256'];files['updates/automaton-interior-v1/'+f['path']]=b
out=repo/'previews/Caseys-Room-Automaton-Interior-Fix.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for n,b in sorted(files.items()):
  i=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None;assert all(z.read(n)==b for n,b in files.items())
print(json.dumps(dict(bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest())))
