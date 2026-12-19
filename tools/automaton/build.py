from pathlib import Path
import hashlib,json,subprocess,sys,zipfile
repo=Path(__file__).resolve().parents[2];here=Path(__file__).resolve().parent
digest=lambda b:hashlib.sha256(b).hexdigest()
media=json.loads((here/'media.json').read_text());files=media['media'].copy()
for n in ['assets/apps/automaton.js','assets/apps/automaton.css']:
 b=(repo/n).read_bytes();files.append(dict(path=n,sha256=digest(b),bytes=len(b)))
shared=[]
for n in ['assets/fonts/ba2f562b0e610d7dd684d865.woff','assets/data/5f17fc239faddaf4a809aacb.gz','assets/audio/59b834072203fbcac7cb06a7.mp3']:
 b=(repo/n).read_bytes();shared.append(dict(path=n,sha256=digest(b),bytes=len(b)))
config=dict(files=files,shared=shared);(here/'install.json').write_text(json.dumps(config,indent=2)+'\n')
if '--apply-repo'in sys.argv:
 script="import fs from 'node:fs';import {patchHtml} from './tools/automaton/install.mjs';const p='Caseys-Room-with-Mood-Ring.html';fs.writeFileSync(p,patchHtml(fs.readFileSync(p,'utf8')));"
 subprocess.run(['node','--input-type=module','-e',script],cwd=repo,check=True)
 p=repo/'assets/manifest.json';m=json.loads(p.read_text());known={a['path']:a for a in m['assets']}
 for f in files:
  if 'mime'in f:
   if f['path']not in known:m['assets'].append(f)
   else:assert known[f['path']]==f
  elif f['path']not in m['apps']:m['apps'].append(f['path'])
 html=(repo/'Caseys-Room-with-Mood-Ring.html').read_bytes();m['htmlBytes']=len(html);m['htmlSha256']=digest(html);p.write_text(json.dumps(m,indent=2)+'\n')
payload={n:(repo/n).read_bytes()for n in ['Add Automaton to Casey.cmd','tools/automaton/install.mjs']};payload['AUTOMATON.txt']=(here/'README.txt').read_bytes();payload['updates/automaton-v1/install.json']=(here/'install.json').read_bytes()
for f in files:
 b=(repo/f['path']).read_bytes();assert digest(b)==f['sha256'];payload['updates/automaton-v1/'+f['path']]=b
out=repo/'previews/Caseys-Room-Automaton.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for n,b in sorted(payload.items()):
  i=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None;assert all(z.read(n)==b for n,b in payload.items())
print(json.dumps(dict(bytes=out.stat().st_size,sha256=digest(out.read_bytes()))))
