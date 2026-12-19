"""Pack the isolated walking comparison. Include code only, with local media imports."""
from pathlib import Path
import hashlib,json,zipfile
repo=Path(__file__).resolve().parents[2]
names=['Preview Pete Walking.cmd','tools/gratitude-farm/build-pete-walk.mjs','tools/gratitude-farm/build-local.mjs','tools/gratitude-farm/PETE-WALK-README.txt']
names+=sorted(str(p.relative_to(repo))for p in (repo/'tools/gratitude-farm/pete-walk').iterdir()if p.is_file())
out=repo/'previews/Gratitude-Farm-Pete-Walking-Test.zip'
with zipfile.ZipFile(out,'w')as z:
 for name in sorted(names):
  raw=(repo/name).read_bytes()
  assert not any(s in raw for s in [b'data:image/png;base64,iVBOR',b'data:audio/ogg;base64,T2dnUw',b'data:video/mp4;base64,AAAA'])
  i=zipfile.ZipInfo(name,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:
 assert z.testzip()is None and all(z.read(n)==(repo/n).read_bytes()for n in names)
print(json.dumps({'file':str(out),'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'gameMediaIncluded':False,'outdoorPreviewUpdated':False}))
