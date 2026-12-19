"""Build only the five changed window files for already-installed Penny Library."""
from pathlib import Path
import hashlib,json,zipfile
repo=Path(__file__).resolve().parents[2];tools=repo/'tools/penny-library';spec=json.loads((tools/'install.json').read_text());names={'Penny-Library-Window.html','assets/host/penny-library-host.js','assets/host/penny-library-host.css','assets/window/window.js','assets/window/window.css'}
files=[r for r in spec['files'] if r['source'] in names];assert len(files)==5 and all(r['bundled'] and r.get('allowed') for r in files)
update={**spec,'updateOnly':True,'files':files};record=tools/'resize-update.json';record.write_text(json.dumps(update,indent=2)+'\n')
entries={'Resize Penny Library.cmd':repo/'Resize Penny Library.cmd','PENNY-LIBRARY-RESIZE.txt':tools/'RESIZE-README.txt','tools/penny-library/install.mjs':tools/'install.mjs','updates/penny-library-resize-v1/install.json':record,'updates/penny-library-resize-v1/loader.js':tools/'loader.js'}
for r in files:entries['updates/penny-library-resize-v1/'+r['path']]=repo/r['path']
dest=repo/'previews/Caseys-Room-Penny-Library-Resize.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for n,p in sorted(entries.items()):z.write(p,n)
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None
 for n,p in entries.items():assert hashlib.sha256(z.read(n)).digest()==hashlib.sha256(p.read_bytes()).digest()
(repo/'previews/Caseys-Room-Penny-Library-Resize-Fix.zip').write_bytes(dest.read_bytes())
print(json.dumps({'changedProgramFiles':len(files),'zipBytes':dest.stat().st_size,'noArtworkOrSoundFiles':True}))
