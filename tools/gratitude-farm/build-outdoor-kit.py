"""Package public code and generated scenery; no game audio, video, font or sprites."""
from pathlib import Path
import hashlib,json,zipfile
repo=Path(__file__).resolve().parents[2]
payload=repo/'tools/gratitude-farm/outdoor'
names=['Update Gratitude Farm Preview.cmd','Build Gratitude Farm Outdoor.cmd','tools/gratitude-farm/build-outdoor.mjs','tools/gratitude-farm/build-local.mjs','tools/gratitude-farm/OUTDOOR-README.txt']
names.extend(str(p.relative_to(repo)) for p in payload.rglob('*') if p.is_file())
spec=json.loads((payload/'sources.json').read_text())
art={r['path']:r for r in spec['images'].values() if r['group']=='kit'}
assert len(art)==1
for name in names:
 b=(repo/name).read_bytes()
 if name.endswith('.png'):
  r=art[name];assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
 else:assert not any(s in b for s in [b'data:image/png;base64,iVBOR',b'data:audio/ogg;base64,T2dnUw',b'data:video/mp4;base64,AAAA'])
out=repo/'previews/Gratitude-Farm-Outdoor-Mockup-Code.zip'
with zipfile.ZipFile(out,'w') as z:
 for name in sorted(names):
  i=zipfile.ZipInfo(name,(1980,1,1,0,0,0));i.external_attr=0o100644<<16
  z.writestr(i,(repo/name).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 assert all(z.read(name)==(repo/name).read_bytes() for name in names)
print(json.dumps({'file':str(out),'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'privateGameMediaIncluded':False,'authenticTitleRecordingIncluded':False}))

# Existing installations receive code changes only, without the unchanged scenery.
changed=['tools/gratitude-farm/OUTDOOR-README.txt','tools/gratitude-farm/outdoor/app.js','tools/gratitude-farm/outdoor/sources.json']
update=repo/'previews/Gratitude-Farm-Four-Direction-Walking-Update.zip'
with zipfile.ZipFile(update,'w')as z:
 for name in changed:
  i=zipfile.ZipInfo(name,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,(repo/name).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(update)as z:assert z.testzip()is None and all(z.read(n)==(repo/n).read_bytes()for n in changed)
print(json.dumps({'update':str(update),'bytes':update.stat().st_size,'sha256':hashlib.sha256(update.read_bytes()).hexdigest(),'privateMediaIncluded':False}))
