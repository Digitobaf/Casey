"""Archive reproducible study code only; live review needs no installation."""
from pathlib import Path
import hashlib,json,zipfile
repo=Path(__file__).resolve().parents[2];folder=repo/'tools/gratitude-farm/chicken-study'
names=['README.txt','app.js','template.html','sources.json','build.py'];out=repo/'previews/Gratitude-Farm-Chicken-Study-Code.zip'
with zipfile.ZipFile(out,'w')as z:
 for name in names:
  p=folder/name;raw=p.read_bytes();assert not any(s in raw for s in[b'data:image/png;base64,iVBOR',b'data:video/mp4;base64,AAAA'])
  info=zipfile.ZipInfo(str(p.relative_to(repo)),(1980,1,1,0,0,0));info.external_attr=0o100644<<16;z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None
print(json.dumps({'file':str(out),'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'gameMediaIncluded':False}))
