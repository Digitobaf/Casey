from pathlib import Path
import zipfile,hashlib,json
repo=Path(__file__).resolve().parents[2];here=Path(__file__).resolve().parent
payload={n:(repo/n).read_bytes()for n in ['Apply Lara Pistol Sounds.cmd','tools/lara-pistol-sounds/install.mjs']};payload['LARA-PISTOL-SOUNDS.txt']=(here/'README.txt').read_bytes();payload['updates/lara-pistol-sounds-v1/patch.json']=(here/'patch.json').read_bytes();out=repo/'previews/Caseys-Room-Lara-Pistol-Sounds.zip'
with zipfile.ZipFile(out,'w')as z:
 for n,b in sorted(payload.items()):
  i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:
 assert z.testzip()is None and all(z.read(n)==b for n,b in payload.items());assert not any(n.endswith(('.png','.mp3','.html'))for n in z.namelist())
print(json.dumps(dict(bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),publicKitContainsAudio=False)))
