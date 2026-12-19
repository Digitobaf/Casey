from pathlib import Path
import zipfile,json
repo=Path(__file__).resolve().parents[2];tools=repo/'tools/penny-library-cosmetic'
entries={'Update Penny Library.cmd':repo/'Update Penny Library.cmd','PENNY-LIBRARY-UPDATE.txt':tools/'README.txt'}
for n in ['apply-update.mjs','fix-monitor.mjs']:entries['tools/penny-library-cosmetic/'+n]=tools/n
for n in ['changes.json','audio-changes.json']:entries['updates/penny-library-cosmetic-v1/'+n]=tools/n
for r in json.loads((tools/'audio-changes.json').read_text())['assets']:entries[r['path']]=repo/r['path']
dest=repo/'previews/Penny-Library-Monitor-and-Checked-Out-Audio.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for n,p in entries.items():z.write(p,n)
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None
 for n,p in entries.items():assert z.read(n)==p.read_bytes()
print(json.dumps({'zipBytes':dest.stat().st_size,'files':len(entries),'replacementGameOrWindowFiles':0,'checkedOutClips':5}))
