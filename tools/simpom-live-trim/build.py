"""Package a CSS-only selective Live Mode correction for existing Casey installations."""
from pathlib import Path
import hashlib,json,zipfile
repo=Path(__file__).resolve().parents[2]
names=['Fix SimPom Live Mode Trim.cmd','tools/simpom-live-trim/install.mjs','tools/simpom-live-trim/README.txt'];out=repo/'previews/Caseys-Room-SimPom-Live-Trim-Fix.zip'
with zipfile.ZipFile(out,'w')as z:
 for n in sorted(names):
  i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,(repo/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None and all(z.read(n)==(repo/n).read_bytes()for n in names)
print(json.dumps(dict(bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest())))
