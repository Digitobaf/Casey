from pathlib import Path
import zipfile,hashlib,json
repo=Path(__file__).resolve().parents[2];files={}
for n in ['Apply SimPom Console Update.cmd','tools/simpom-edge/install.mjs']:files[n]=(repo/n).read_bytes()
files['updates/simpom-edge-v1/patches.json']=(repo/'tools/simpom-edge/patches.json').read_bytes();files['SIMPOM-PLACEMENT.txt']=(repo/'tools/simpom-edge/README.txt').read_bytes();out=repo/'previews/Caseys-Room-SimPom-Console-Update.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for n,b in sorted(files.items()):
  i=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None;assert all(z.read(n)==b for n,b in files.items())
print(json.dumps({'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'newMedia':0}))
