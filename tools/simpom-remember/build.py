from pathlib import Path
import json,hashlib,subprocess,zipfile
repo=Path(__file__).resolve().parents[2];prefix='updates/simpom-remember-v1/';files={};config={'version':'simpom-remember-v1','runtime':[],'serverPatches':json.loads((repo/'tools/simpom-remember/server-patches.json').read_text())};sha=lambda b:hashlib.sha256(b).hexdigest()
for n,required in [('aim-local/simpom-music.mjs',False),('assets/apps/simpom/catalog-music.js',True)]:
 b=(repo/n).read_bytes();allowed=[sha(b)]
 if required:allowed.append(sha(subprocess.check_output(['git','show','ae105e0194b8102567acfcc30ddf48ef62bab786:'+n],cwd=repo)))
 config['runtime'].append({'path':n,'sha256':sha(b),'allowed':sorted(set(allowed)),'required':required});files[prefix+n]=b
files[prefix+'install.json']=(json.dumps(config,indent=2)+'\n').encode()
for n in ['Apply SimPom Remember Music.cmd','tools/simpom-remember/install.mjs']:files[n]=(repo/n).read_bytes()
files['SIMPOM-REMEMBER-MUSIC.txt']=(repo/'tools/simpom-remember/README.txt').read_bytes();out=repo/'previews/Caseys-Room-SimPom-Remember-Music.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for n,b in sorted(files.items()):
  i=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None;assert all(z.read(n)==b for n,b in files.items());assert not any('.aim-runtime/'in n for n in z.namelist())
print(json.dumps({'bytes':out.stat().st_size,'sha256':sha(out.read_bytes()),'runtimeFiles':len(config['runtime']),'newMedia':0}))
