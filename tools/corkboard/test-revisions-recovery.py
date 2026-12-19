"""Recover supported partial updates, nested extraction and verify the active server copy."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,zipfile,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
repo=Path(__file__).resolve().parents[2];base='1d156b979b72fbab777d3b2650e050f7a283fd4a';spec=json.loads((repo/'tools/corkboard/revisions-install.json').read_text());old=json.loads(subprocess.check_output(['git','show','2649c891a06970d497497e6ca63704ecc4251b98:tools/corkboard/revisions-install.json'],cwd=repo));notes=(repo/'tools/corkboard/fix-notes.mjs').as_uri();sharp=json.loads((repo/'tools/corkboard/sharp-postits-install.json').read_text())['patches']
variants=[]
for commit in ['d3a3234b744403d98463a1bd56e5e31b957efd8e','3a6b48185510c715f8f50814943fe5ee6df843d4','cea0a4e620233f07141f212345934678c0351a31']:
 raw=subprocess.check_output(['git','show',commit+':assets/apps/corkboard.js'],cwd=repo)
 if commit.startswith('cea'):
  text=raw.decode()
  for p in sharp:assert text.count(p['before'])==1;text=text.replace(p['before'],p['after'])
  raw=text.encode();label='new-board+sharp-without-notes'
 else:
  raw=subprocess.check_output(['node','--input-type=module','-e',f"import fs from 'node:fs';import {{patch}} from {json.dumps(notes)};process.stdout.write(patch(fs.readFileSync(0,'utf8')));"],input=raw);label=commit[:7]+'+notes'
 assert hashlib.sha256(raw).hexdigest()not in old['files'][0]['allowed'];assert hashlib.sha256(raw).hexdigest()in spec['files'][0]['allowed'];variants.append((label,raw))
raw=subprocess.check_output(['git','show',base+':assets/apps/corkboard.js'],cwd=repo);variants.append(('Windows-CRLF-with-BOM',b'\xef\xbb\xbf'+raw.replace(b'\n',b'\r\n')))
with tempfile.TemporaryDirectory(prefix='corkboard-recovery-')as temp:
 outer=Path(temp);kit_zip=repo/'previews/Caseys-Room-Cork-Board-Revisions.zip';repair_zip=repo/'previews/Caseys-Room-Cork-Board-Installer-Fix.zip'
 for i,(label,js)in enumerate(variants):
  root=outer/str(i);root.mkdir()
  for name in ['assets/apps/corkboard.css','assets/apps/corkboard.json','assets/manifest.json']:
   p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(subprocess.check_output(['git','show',base+':'+name],cwd=repo))
  (root/'assets/apps/corkboard.js').write_bytes(js)
  with zipfile.ZipFile(kit_zip)as z:z.extractall(root)
  r=subprocess.run(['node',str(root/'tools/corkboard/apply-revisions.mjs'),str(root)],capture_output=True,text=True);assert r.returncode==0,(label,r.stderr)
  assert(root/'assets/apps/corkboard.js').read_bytes()==(repo/'assets/apps/corkboard.js').read_bytes();assert len(json.loads((root/'assets/apps/corkboard.json').read_text())['decorations'])==76
 # The small repair may be extracted at Casey's root while the original full kit is in a child folder.
 root=outer/'nested';root.mkdir()
 for name in ['assets/apps/corkboard.js','assets/apps/corkboard.css','assets/apps/corkboard.json','assets/manifest.json']:
  p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(subprocess.check_output(['git','show',base+':'+name],cwd=repo))
 child=root/'Caseys-Room-Cork-Board-Revisions'
 with zipfile.ZipFile(__import__('io').BytesIO(subprocess.check_output(['git','show','2649c891a06970d497497e6ca63704ecc4251b98:previews/Caseys-Room-Cork-Board-Revisions.zip'],cwd=repo)))as z:z.extractall(child)
 with zipfile.ZipFile(repair_zip)as z:z.extractall(root)
 helper=root/'tools/corkboard/apply-revisions.mjs';r=subprocess.run(['node',str(helper)],capture_output=True,text=True);assert r.returncode==0,r.stderr;assert len(json.loads((root/'assets/apps/corkboard.json').read_text())['decorations'])==76;assert 'Update payload: '+str(child)in r.stdout;assert(root/'Cork Board Update Result.txt').is_file()
 # Replace the nested launcher's old helper/spec too before checking its parent detection.
 with zipfile.ZipFile(repair_zip)as z:z.extractall(child)
 r=subprocess.run(['node',str(child/'tools/corkboard/apply-revisions.mjs')],capture_output=True,text=True);assert r.returncode==0,r.stderr;assert 'Casey folder: '+str(root)in r.stdout
 class Handler(BaseHTTPRequestHandler):
  mismatch=False
  def do_GET(self):
   p=root/self.path.split('?',1)[0].lstrip('/');body=p.read_bytes()if not self.mismatch else b'old served copy';self.send_response(200);self.end_headers();self.wfile.write(body)
  def log_message(self,*args):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start()
 try:
  code=f"import{{verifyRunningCasey}}from {json.dumps(helper.as_uri())};console.log(JSON.stringify(await verifyRunningCasey({json.dumps(str(root))},{{origin:'http://127.0.0.1:{server.server_port}'}})));";r=subprocess.check_output(['node','--input-type=module','-e',code]);assert json.loads(r)['status']=='verified';Handler.mismatch=True;r=subprocess.check_output(['node','--input-type=module','-e',code]);assert json.loads(r)['status']=='mismatch'
 finally:server.shutdown();server.server_close()
 report=dict(validEarlierPartialFixesAccepted=[name for name,_ in variants],oldInstallerRejectionReproduced=True,nestedFullKitFindsInstalledParent=True,smallRepairReusesNestedFullPayload=True,resultFileWritten=True,activeServedFilesVerified=True,differentServedCopyDetected=True);(repo/'tools/corkboard/recovery-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
