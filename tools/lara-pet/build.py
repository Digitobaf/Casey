from pathlib import Path
import hashlib,json,zipfile,subprocess
repo=Path(__file__).resolve().parents[2];here=Path(__file__).resolve().parent
names=['assets/apps/lara-pet.js','assets/apps/lara-pet.css','assets/apps/lara-manifest.json'];files=[]
for n in names:
 b=(repo/n).read_bytes();files.append(dict(path=n,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),allowed=[hashlib.sha256(subprocess.check_output(['git','show',base+':'+n],cwd=repo)).hexdigest()for base in ['6439ea29dc538e7bbcac7b03ed91bc836564d7da','8ccfc84d0c89413fd1a6c7f788fa45114e3ac028']]))
loader=(here/'loader.js').read_bytes();config=dict(files=files,media=json.loads((here/'media.json').read_text()),loaderSha256=hashlib.sha256(loader).hexdigest());(here/'install.json').write_text(json.dumps(config,indent=2)+'\n')
for f in config['media']:
 b=(repo/f['path']).read_bytes();assert len(b)==f['bytes']and hashlib.sha256(b).hexdigest()==f['sha256']
payload={n:(repo/n).read_bytes()for n in ['Update Lara to v3.cmd','tools/lara-pet/install.mjs']};payload['LARA.txt']=(here/'README.txt').read_bytes();payload['updates/lara-pet-v3/install.json']=(here/'install.json').read_bytes();payload['updates/lara-pet-v3/loader.js']=loader
for n in names:payload['updates/lara-pet-v3/'+n]=(repo/n).read_bytes()
out=repo/'previews/Caseys-Room-Lara-v3.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for n,b in sorted(payload.items()):
  i=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None;assert all(z.read(n)==b for n,b in payload.items());assert not any(n.endswith(('.png','.mp3','.wav'))for n in z.namelist())
print(json.dumps(dict(bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),localMedia=len(config['media']),publicKitContainsArtwork=False)))
