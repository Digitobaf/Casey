"""Package code and generated scenery only; all game media is imported on the owner's PC."""
from pathlib import Path
import hashlib,json,zipfile
repo=Path(__file__).resolve().parents[2];payload=repo/'tools/gratitude-farm/cow-study';names=['Build Gratitude Farm.cmd','tools/gratitude-farm/build-local.mjs','tools/gratitude-farm/README.txt','tools/gratitude-farm/cow-study/app.js','tools/gratitude-farm/cow-study/template.html','tools/gratitude-farm/cow-study/sources.json'];names.extend(str(p.relative_to(repo))for p in(payload/'media').glob('*.png'))
spec=json.loads((payload/'sources.json').read_text());allowed_art={r['path']:r for r in spec['images'].values()if r['group']=='kit'};assert len(allowed_art)==1
for n in names:
 if n.endswith('.png'):
  r=allowed_art[n];b=(repo/n).read_bytes();assert len(b)==r['bytes']and hashlib.sha256(b).hexdigest()==r['sha256']
 else:
  b=(repo/n).read_bytes();assert not any(x in b for x in [b'data:image/png;base64,iVBOR',b'data:audio/ogg;base64,T2dnUw',b'data:video/mp4;base64,AAAA'])
out=repo/'previews/Gratitude-Farm-Cow-Study-Code.zip'
with zipfile.ZipFile(out,'w')as z:
 for n in sorted(names):
  i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,(repo/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None and all(z.read(n)==(repo/n).read_bytes()for n in names)
print(json.dumps(dict(file=str(out),bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),privateGameMediaIncluded=False)))
