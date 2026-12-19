"""Install the approved standalone runtime as an additive Casey app and build its small installer."""
from pathlib import Path
import hashlib,json,mimetypes,os,re,subprocess,zipfile
from urllib.parse import unquote
ROOT=Path(__file__).resolve().parents[2];SOURCE=ROOT/'previews/penny-library-standalone';TOOLS=ROOT/'tools/penny-library';PREFIX='assets/apps/penny-library/';REV='10388c0434676c397113ea4fd33c499f7e292c5c'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def prepare():
 config=json.loads(subprocess.check_output(['node','-e','global.window={};'+(SOURCE/'assets/config.js').read_text()+';console.log(JSON.stringify(window.PENNY_LIBRARY_CONFIG))'],text=True))
 paths={'The-Penny-Library.html','Penny-Library-Window.html','assets/config.js','assets/data.js','assets/real-books.js','assets/game.js','assets/window/window.css','assets/window/window.js','assets/host/penny-library-host.js','assets/host/penny-library-host.css'}
 def collect(v):
  if isinstance(v,str) and v.startswith('assets/'):paths.add(unquote(v))
  elif isinstance(v,dict):
   for x in v.values():collect(x)
  elif isinstance(v,list):
   for x in v:collect(x)
 collect(config)
 for name in re.findall(r"url\(['\"]?([^)'\"]+)",(SOURCE/'The-Penny-Library.html').read_text()):
  if name.startswith("assets/"):paths.add(name)
 paths.update(str(p.relative_to(SOURCE)) for p in (SOURCE/'assets/fonts').iterdir() if p.suffix.lower() in {'.txt','.md'})
 paths.add('assets/art/brick-frame-original/brick frame.png')
 paths.update({'assets/catalog/CC0-1.0.txt','assets/catalog/README.md','assets/catalog/catalog-provenance.json'})
 try:previous=json.loads(subprocess.check_output(['git','show','HEAD:tools/penny-library/install.json'],cwd=ROOT,text=True))
 except subprocess.CalledProcessError:previous={'files':[]}
 prior={r['path']:r for r in previous['files']}
 files=[]
 for rel in sorted(paths):
  source=SOURCE/rel;assert source.is_file(),rel;target=ROOT/(PREFIX+rel);target.parent.mkdir(parents=True,exist_ok=True)
  if target.exists():
   if digest(target)!=digest(source):target.unlink();os.link(source,target)
  else:os.link(source,target)
  mime={'.js':'text/javascript','.css':'text/css','.html':'text/html','.svg':'image/svg+xml','.ttf':'font/ttf','.mp3':'audio/mpeg','.txt':'text/plain','.md':'text/plain'}.get(source.suffix,mimetypes.guess_type(rel)[0] or 'application/octet-stream')
  code=source.suffix in {'.html','.css','.js','.json','.txt','.md'}
  record={'path':PREFIX+rel,'source':rel,'sha256':digest(source),'bytes':source.stat().st_size,'mime':mime,'bundled':code}
  old=prior.get(record['path'])
  if code and old:
   history=[{k:v[k] for k in ['sha256','bytes','mime']} for v in [old,*old.get('allowed',[])] if v['sha256']!=record['sha256']]
   if history:record['allowed']=list({v['sha256']:v for v in history}.values())
  files.append(record)
 block=(TOOLS/'loader.js').read_bytes();loader=ROOT/'assets/runtime/asset-loader.js';before=loader.read_bytes()
 if block not in before:
  assert b'BEGIN CASEY PENNY LIBRARY MODULE' not in before
  loader.write_bytes(before+b'\n'+block)
 spec={'version':1,'sourceCommit':REV,'downloadBase':f'https://raw.githubusercontent.com/Digitobaf/RandomProjects/{REV}/previews/penny-library-standalone/','loaderSha256':hashlib.sha256(block).hexdigest(),'files':files}
 (TOOLS/'install.json').write_text(json.dumps(spec,indent=2)+'\n')
 mp=ROOT/'assets/manifest.json';manifest=json.loads(mp.read_text());mapping={r['path']:r for r in manifest['assets']}
 for r in files:mapping[r['path']]={k:r[k] for k in ['path','sha256','bytes','mime']}
 manifest['assets']=list(mapping.values())
 for rel in [PREFIX+'assets/host/penny-library-host.js',PREFIX+'Penny-Library-Window.html']:
  if rel not in manifest['apps']:manifest['apps'].append(rel)
 mp.write_text(json.dumps(manifest,indent=2)+'\n')
 return spec

def package(spec):
 entries={'Add Penny Library to Casey.cmd':ROOT/'Add Penny Library to Casey.cmd','PENNY-LIBRARY-INSTALL.txt':TOOLS/'README.txt','tools/penny-library/install.mjs':TOOLS/'install.mjs','updates/penny-library-v1/install.json':TOOLS/'install.json','updates/penny-library-v1/loader.js':TOOLS/'loader.js'}
 for r in spec['files']:
  if r['bundled']:entries['updates/penny-library-v1/'+r['path']]=ROOT/r['path']
 dest=ROOT/'previews/Caseys-Room-Penny-Library.zip'
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for name,p in sorted(entries.items()):z.write(p,name)
 with zipfile.ZipFile(dest) as z:
  assert z.testzip() is None
  assert all(hashlib.sha256(z.read(name)).hexdigest()==digest(p) for name,p in entries.items())
 print(json.dumps({'runtimeFiles':len(spec['files']),'runtimeBytes':sum(r['bytes'] for r in spec['files']),'kitBytes':dest.stat().st_size,'kit':str(dest)}))
if __name__=='__main__':package(prepare())
