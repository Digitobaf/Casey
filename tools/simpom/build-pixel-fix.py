"""Package native-size pixel and side-arrow corrections; protect unknown local code."""
from pathlib import Path
import subprocess,json,hashlib,zipfile,shutil,argparse
parser=argparse.ArgumentParser();parser.add_argument('--app-dir',type=Path,required=True);args=parser.parse_args()
repo=Path(__file__).resolve().parents[2];src=repo/'previews/simpom';base='278504a5901880d0167c2a91c7efd796dac3494f'
def sha(b):return hashlib.sha256(b).hexdigest()
def old(n):return subprocess.check_output(['git','show',base+':previews/simpom/'+n],cwd=repo)
runtime=['SimPom.html','style.css','game-panel-controls.js','assets/manifest.json','BUTTON-SOURCE.json','NATIVE-CONSOLE-SOURCE.json','COMPACT-UI.md','OPEN ME.txt','SYNC-v16.json','VERIFICATION-v16.json']
config={'version':'simpom-v16','runtime':[],'allowedInstalled':{},'allowedOptional':{}}
files={}
for n in runtime:
 b=(src/n).read_bytes();files['updates/simpom-v16/'+n]=b;config['runtime'].append({'path':n,'bytes':len(b),'sha256':sha(b)})
for n in ['SimPom.html','style.css','player.js','catalog-music.js','catalog-music.css','objects.js','behaviors.js','render-model.js','rendering.js','motion-masks.js','upscales.js','game-panel-controls.js','assets/manifest.json']:
 config['allowedInstalled'][n]=sorted({sha(old(n)),sha((src/n).read_bytes())})
config['allowedOptional']['game-panel-controls.js']=sorted({sha(old('game-panel-controls.js')),sha((src/'game-panel-controls.js').read_bytes())})
files['updates/simpom-v16/install.json']=(json.dumps(config,indent=2)+'\n').encode()
manifest=json.loads((src/'assets/manifest.json').read_text())['assets'];previous=json.loads(old('assets/manifest.json'))['assets'];new=[]
for n,meta in manifest.items():
 if n in previous:assert meta==previous[n],n
 else:new.append(n)
 p=src/n if (src/n).exists()else args.app_dir/n;b=p.read_bytes();assert sha(b)==meta['sha256'] and len(b)==meta['bytes'],n
 if n not in previous:files[n]=b
assert len(new)==2
for n in ['Apply SimPom Pixel Fix.cmd','tools/simpom/install-pixel-fix.mjs']:files[n]=(repo/n).read_bytes()
files['OPEN ME.txt']=(src/'OPEN ME.txt').read_bytes()
out=repo/'previews/SimPom-Pixel-Fix.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for n,b in sorted(files.items()):
  assert '..'not in Path(n).parts
  info=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));info.external_attr=0o100644<<16;z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip() is None
print(json.dumps({'bytes':out.stat().st_size,'sha256':sha(out.read_bytes()),'newMedia':new,'media':len(manifest)}))
