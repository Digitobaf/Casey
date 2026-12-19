"""Build the safe, changed-media-only SimPom update kit."""
from pathlib import Path
import json,hashlib,subprocess,zipfile,shutil
import argparse,tempfile,atexit
parser=argparse.ArgumentParser(description='Validate a complete media set and package matching SimPom code plus new media.')
parser.add_argument('--app-dir',required=True,type=Path,help='Complete media store; existing installed app or extracted prior releases')
parser.add_argument('--base',default='14c00994cdf05e52606ba537b88ba15a3812fa7f')
parser.add_argument('--music-base',default='172380b865da5dc51e11ece236f505d85677ce84')
args=parser.parse_args();repo=Path(__file__).resolve().parents[2];src=repo/'previews/simpom';base=args.base;work=Path(tempfile.mkdtemp(prefix='simpom-kit-'));atexit.register(shutil.rmtree,work);payload=work/'kit';payload.mkdir()
def sha(data):return hashlib.sha256(data).hexdigest()
runtime=['SimPom.html','style.css','player.js','catalog-music.js','catalog-music.css','render-model.js','rendering.js','motion-masks.js','objects.js','behaviors.js','upscales.js','assets/manifest.json','README-for-Pollux.md','OBJECT-NOTES.md','LOCAL-MUSIC.md','OPEN ME.txt','SYNC-v9.json','VERIFICATION.json']
config={'version':'simpom-v9','runtime':[],'allowedInstalled':{},'allowedOptional':{}}
for n in runtime:
 data=(src/n).read_bytes();target=payload/'updates/simpom-v9'/n;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data);config['runtime'].append({'path':n,'sha256':sha(data),'bytes':len(data)})
for n in ['SimPom.html','player.js','objects.js','behaviors.js','rendering.js','render-model.js','motion-masks.js','upscales.js']:
 old=subprocess.check_output(['git','show',base+':previews/simpom/'+n],cwd=repo);values=[sha(old),sha((src/n).read_bytes())]
 if n in ['SimPom.html','player.js']:
  candidate=subprocess.check_output(['git','show',args.music_base+':previews/simpom/'+n],cwd=repo);values.append(sha(candidate))
 config['allowedInstalled'][n]=sorted(set(values))
for n in ['catalog-music.js','catalog-music.css']:
 values=[sha((src/n).read_bytes()),sha(subprocess.check_output(['git','show',args.music_base+':previews/simpom/'+n],cwd=repo))]
 config['allowedOptional'][n]=sorted(set(values))
(payload/'updates/simpom-v9/install.json').write_text(json.dumps(config,indent=2)+'\n')
manifest=json.load(open(src/'assets/manifest.json'))['assets'];previous=json.loads(subprocess.check_output(['git','show',base+':previews/simpom/assets/manifest.json'],cwd=repo))['assets'];new=[n for n in manifest if n not in previous]
for n in manifest:
 if n in previous:assert manifest[n]==previous[n],n
 data=(src/n).read_bytes()if(src/n).exists()else(args.app_dir/n).read_bytes();assert sha(data)==manifest[n]['sha256']and len(data)==manifest[n]['bytes'],n
for n in new:
 out=payload/n;out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src/n,out)
for n in ['Apply SimPom Update.cmd','tools/simpom/install-update.mjs']:
 out=payload/n;out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(repo/n,out)
(payload/'OPEN ME.txt').write_text((src/'OPEN ME.txt').read_text())
out=repo/'previews/SimPom-UI-Music-Update.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for f in sorted(payload.rglob('*')):
  if not f.is_file():continue
  n=f.relative_to(payload).as_posix();assert'..'not in Path(n).parts and not n.endswith(('.gba','.sav','.env'))
  info=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));info.external_attr=0o100644<<16;z.writestr(info,f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:
 assert z.testzip()is None
 for n in z.namelist():assert z.read(n)==(payload/n).read_bytes()
assert len(new)==95,len(new)
result={'bytes':out.stat().st_size,'sha256':sha(out.read_bytes()),'newMedia':len(new),'runtime':len(runtime),'referencedMedia':len(manifest)};print(json.dumps(result))
