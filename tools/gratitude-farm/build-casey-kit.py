"""Package the desktop integration and font patch without original game/font media."""
from pathlib import Path
import hashlib,json,zipfile
repo=Path(__file__).resolve().parents[2];spec=json.loads((repo/'tools/gratitude-farm/casey/install.json').read_text());names=['Add Gratitude Farm to Casey.cmd','Apply Farm and Note Fonts.cmd','Add Cork Board Fonts.cmd','GRATITUDE-FARM-INTEGRATION.md','tools/gratitude-farm/install-casey.mjs','tools/gratitude-farm/build-local.mjs','tools/gratitude-farm/casey/install.json','tools/gratitude-farm/casey/loader.js','tools/corkboard/apply-revisions.mjs','tools/corkboard/add-note-fonts.mjs','updates/corkboard-fonts-v1/patches.json'];names += [r['path']for r in spec['files']];names += [r['bundled']for r in spec['media']if r.get('bundled')];names=sorted(set(names));out=repo/'previews/Caseys-Room-Gratitude-Farm-Integration.zip'
with zipfile.ZipFile(out,'w')as z:
 for name in names:
  assert not name.startswith('assets/gratitude-farm/')and not name.endswith(('.mp4','.mp3','.wav','.ogg','.woff2','.ttf','.bin'));b=(repo/name).read_bytes();assert b';base64,iVBOR'not in b and b';base64,AAAA'not in b;i=zipfile.ZipInfo(name,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None and all(z.read(n)==(repo/n).read_bytes()for n in names)
print({'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'originalGameAndFontMediaIncluded':False})
