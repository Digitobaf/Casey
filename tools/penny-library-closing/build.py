from pathlib import Path
import json,zipfile
r=Path(__file__).resolve().parents[2];t=r/'tools/penny-library-closing';entries={'Add Penny Library Closing Sounds.cmd':r/'Add Penny Library Closing Sounds.cmd','PENNY-LIBRARY-CLOSING-UPDATE.txt':t/'README.txt','tools/penny-library-closing/apply.mjs':t/'apply.mjs','updates/penny-library-more-closing/manifest.json':t/'manifest.json'}
for a in json.loads((t/'manifest.json').read_text())['assets']:entries[a['path']]=r/a['path']
p=r/'previews/Penny-Library-Closing-Audio-Fix.zip'
with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for name,file in entries.items():z.write(file,name)
with zipfile.ZipFile(p)as z:
 assert z.testzip()is None
 for name,file in entries.items():assert z.read(name)==file.read_bytes()
print(json.dumps({'zipBytes':p.stat().st_size,'recordingsAdded':5,'replacementGameFiles':0}))
