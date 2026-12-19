"""Build a selective two-file patch from the last delivered Cork Board version."""
from pathlib import Path
import difflib,hashlib,json,subprocess,zipfile
repo=Path(__file__).resolve().parents[2];base='d1e504e341dc66b0b3e0576be636721c703d1628';files=[]
for name in ['assets/apps/corkboard.js','assets/apps/corkboard.css']:
 before=subprocess.check_output(['git','show',base+':'+name],cwd=repo).decode();after=(repo/name).read_text();a=before.splitlines(keepends=True);b=after.splitlines(keepends=True);changes=[]
 for tag,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
  if tag!='equal':
   old=''.join(a[i:j]);new=''.join(b[k:l]);assert old and new and before.count(old)==1 and after.count(new)==1
   changes.append(dict(before=old,after=new))
 check=before
 for p in changes:check=check.replace(p['before'],p['after'])
 assert check==after
 files.append(dict(path=name,changes=changes))
spec=repo/'updates/corkboard-tray-fix-v1/patches.json';spec.parent.mkdir(parents=True,exist_ok=True);spec.write_text(json.dumps(dict(base=base,files=files),indent=2)+'\n')
names=['Fix Cork Board Tray.cmd','tools/corkboard/fix-tray-scrollbar.mjs','tools/corkboard/apply-revisions.mjs','updates/corkboard-tray-fix-v1/patches.json'];payload={n:(repo/n).read_bytes()for n in names}
payload['TRAY-FIX.txt']=b"Extract this kit inside the existing Casey's Room folder. Run Fix Cork Board Tray.cmd.\nThen press Ctrl+F5 in the whole Casey browser page. No launcher restart is needed.\n\nRepairs the ceramic tray's track and rounded moving thumb, and removes the house's\nhover/return/focus box and tooltip. Clicking the house and returning pins still work.\nOnly recognized snippets of the installed Cork Board JS/CSS change. Everything\nelse, including Pollux's TV breathing CSS, artwork, catalog, saved board, Lara,\nmain HTML, fonts and other programs, is retained. Previous files are backed up.\nNo earlier update needs to be rerun; the 76-design tray update must be installed.\n\nThe command finds the installed parent folder, checks syntax, verifies written\nfiles, and reports whether the running localhost server serves those same files.\nSee Cork Board Tray Fix Result.txt if a different active folder is reported.\n"
out=repo/'previews/Caseys-Room-Cork-Board-Tray-Fix.zip'
with zipfile.ZipFile(out,'w')as z:
 for n,b in sorted(payload.items()):
  i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None and all(z.read(n)==b for n,b in payload.items())
print(json.dumps(dict(bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest())))
