"""A cumulative Cork Board update with the exact new supplied board PNG."""
from pathlib import Path
import hashlib,json,subprocess,zipfile
repo=Path(__file__).resolve().parents[2];here=Path(__file__).resolve().parent
bases=['d3a3234b744403d98463a1bd56e5e31b957efd8e','3a6b48185510c715f8f50814943fe5ee6df843d4'];files=[]
for n in ['assets/apps/corkboard.js','assets/apps/corkboard.css','assets/apps/corkboard.json']:
 b=(repo/n).read_bytes();allowed=list(dict.fromkeys(hashlib.sha256(subprocess.check_output(['git','show',base+':'+n],cwd=repo)).hexdigest()for base in bases));files.append(dict(path=n,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),allowed=allowed))
previous=json.loads(subprocess.check_output(['git','show',bases[0]+':tools/corkboard/media.json'],cwd=repo));known={f['path']for f in previous};media=[f for f in json.loads((here/'media.json').read_text())if f['path']not in known];assert len(media)==3
config=dict(files=files,media=media);(here/'board-update.json').write_text(json.dumps(config,indent=2)+'\n')
payload={n:(repo/n).read_bytes()for n in ['Update Cork Board Artwork.cmd','tools/corkboard/update-board.mjs']};payload['updates/corkboard-board-v3/install.json']=(here/'board-update.json').read_bytes()
payload['CORK-BOARD-ARTWORK-UPDATE.txt']=b'Extract into the existing Casey folder. Run Update Cork Board Artwork.cmd, then reload Casey.\n\nUses the exact supplied new board: TV, larger Post-it pack, ceramic house.\nClick the TV to import pictures. Right-click the Post-it pack to choose its color.\nRandom house pulls favor designs not already on the cork. Duplicates remain possible.\nAll previous controls, sounds and save data are retained.\n\nThis update includes the earlier Cork Board controls and click sounds, so it\nworks with either previously delivered version. Only Cork Board code/config,\nthe supplied new PNG and click sounds are installed. Only their new media\nrecords are merged into the installed manifest. HTML, loader, fonts, Lara,\nother apps and browser saves remain unchanged. No font prompt is needed.\n'
for f in files+media:
 b=(repo/f['path']).read_bytes();assert len(b)==f['bytes']and hashlib.sha256(b).hexdigest()==f['sha256'];payload['updates/corkboard-board-v3/'+f['path']]=b
out=repo/'previews/Caseys-Room-Cork-Board-New-Board.zip'
with zipfile.ZipFile(out,'w')as z:
 for n,b in sorted(payload.items()):
  i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None and all(z.read(n)==b for n,b in payload.items());assert not any(n.endswith(('.ttf','.html'))for n in z.namelist())
print(json.dumps(dict(bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),appFiles=3,newBoardPng=True)))
