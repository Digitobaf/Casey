from pathlib import Path
import hashlib,json,subprocess,zipfile
repo=Path(__file__).resolve().parents[2];here=Path(__file__).resolve().parent;base='d3a3234b744403d98463a1bd56e5e31b957efd8e';files=[]
for n in ['assets/apps/corkboard.js','assets/apps/corkboard.css','assets/apps/corkboard.json']:
 b=(repo/n).read_bytes();before=subprocess.check_output(['git','show',base+':'+n],cwd=repo);files.append(dict(path=n,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),allowed=[hashlib.sha256(before).hexdigest()]))
previous=json.loads(subprocess.check_output(['git','show',base+':tools/corkboard/media.json'],cwd=repo));known={f['path']for f in previous};media=[f for f in json.loads((here/'media.json').read_text())if f['path']not in known];assert len(media)==2
config=dict(files=files,media=media);(here/'controls-update.json').write_text(json.dumps(config,indent=2)+'\n');payload={n:(repo/n).read_bytes()for n in ['Update Cork Board.cmd','tools/corkboard/update.mjs']};payload['CORK-BOARD-UPDATE.txt']=b'Extract into the existing Casey folder. Run Update Cork Board.cmd, then reload Casey.\n\nDrag from the house for a random special pin; return it there to remove it.\nClick the egg man to clear the board after confirmation.\nThe three top pins are minimize, maximize/restore and close, left to right.\nTheir hit areas have no labels, outlines or hover effects.\nThe original Post-it package is restored; right-click it to cycle paper colors.\nPhoto pushpins use the real red/yellow/blue heads from the board artwork.\nThe supplied paper and house clicks respect Sound off. The drop pop is retained.\n\nOnly Cork Board code/config and the two new sounds are installed.\nThe installed manifest receives only their new audio records.\nSaved images, notes, positions, rotation, sizes, fonts, existing artwork,\nmain HTML and every other program are preserved. No font prompt is needed.\n';payload['updates/corkboard-controls-v2/install.json']=(here/'controls-update.json').read_bytes()
for f in files+media:
 b=(repo/f['path']).read_bytes();assert len(b)==f['bytes']and hashlib.sha256(b).hexdigest()==f['sha256'];payload['updates/corkboard-controls-v2/'+f['path']]=b
out=repo/'previews/Caseys-Room-Cork-Board-Controls.zip'
with zipfile.ZipFile(out,'w')as z:
 for n,b in sorted(payload.items()):
  i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None and all(z.read(n)==b for n,b in payload.items());assert not any(n.endswith(('.png','.ttf','.html'))for n in z.namelist())
print(json.dumps(dict(bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),appFiles=3,newSounds=2)))
