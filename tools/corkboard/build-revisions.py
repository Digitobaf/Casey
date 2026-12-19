from pathlib import Path
import json,hashlib,zipfile,subprocess
repo=Path(__file__).resolve().parents[2];here=Path(__file__).resolve().parent;base='1d156b979b72fbab777d3b2650e050f7a283fd4a';versions=[base,'9516db03685c757a4321b6fb8dc32c7be5759471','cea0a4e620233f07141f212345934678c0351a31','3a6b48185510c715f8f50814943fe5ee6df843d4','d3a3234b744403d98463a1bd56e5e31b957efd8e'];files=[]
for name in ['assets/apps/corkboard.js','assets/apps/corkboard.css']:
 b=(repo/name).read_bytes();candidates=[subprocess.check_output(['git','show',v+':'+name],cwd=repo)for v in versions]
 if name.endswith('.js'):
  sharp=json.loads((here/'sharp-postits-install.json').read_text())['patches'];notes=(here/'fix-notes.mjs').as_uri()
  for original in list(candidates):
   fixed=subprocess.check_output(['node','--input-type=module','-e',f"import fs from 'node:fs';import {{patch}} from {json.dumps(notes)};process.stdout.write(patch(fs.readFileSync(0,'utf8')));"],input=original);candidates.append(fixed)
   for raw in [original,fixed]:
    code=raw.decode();valid=True
    for patch in sharp:
     if code.count(patch['after'])==1 and patch['before']not in code:continue
     if code.count(patch['before'])!=1:valid=False;break
     code=code.replace(patch['before'],patch['after'])
    if valid:candidates.append(code.encode())
 allowed=list(dict.fromkeys(hashlib.sha256(code.decode().lstrip('\ufeff').replace('\r\n','\n').replace('\r','\n').encode()).hexdigest()for code in candidates));trusted=json.loads((here/'pollux-tv-source.json').read_text())['files'][Path(name).name];allowed=list(dict.fromkeys(allowed+[trusted]));files.append(dict(path=name,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),allowed=allowed))
before=json.loads(subprocess.check_output(['git','show',base+':assets/apps/corkboard.json'],cwd=repo));after=json.loads((repo/'assets/apps/corkboard.json').read_text());assert after['decorations'][:len(before['decorations'])]==before['decorations'];ids={d['id']for d in before['decorations']};added=[d for d in after['decorations']if d['id']not in ids];assert len(added)==31 and len(after['decorations'])==76;media=json.loads((here/'revisions-media.json').read_text());assert len(media)==7
patch=dict(decorations=added,pinPickerArt=after['pinPickerArt'],discardSound=after['discardSound']);spec=dict(files=files,configPatch=patch,media=media);(here/'revisions-install.json').write_text(json.dumps(spec,indent=2)+'\n')
payload={n:(repo/n).read_bytes()for n in ['Apply Cork Board Revisions.cmd','tools/corkboard/apply-revisions.mjs']};payload['updates/corkboard-revisions-v1/install.json']=(here/'revisions-install.json').read_bytes()
for f in files+media:
 b=(repo/f['path']).read_bytes();assert len(b)==f['bytes']and hashlib.sha256(b).hexdigest()==f['sha256'];payload['updates/corkboard-revisions-v1/'+f['path']]=b
payload['CORK-BOARD-REVISIONS.txt']=b'Extract into the existing Casey folder. Run Apply Cork Board Revisions.cmd, then reload Casey.\n\nPost-its now have square corners. Resizing a photo keeps its pushpin size fixed.\nDiscarded photos and Post-its play the supplied new sound. Sound off still mutes it.\nClick the ceramic house for the supplied 25-compartment pin selection tray.\nScroll with its arrows, thumb or mouse wheel. Click or drag a pin onto the cork.\nEscape or clicking outside closes the tray. Drag a placed pin back to the house\nto remove it. The catalog keeps the 45 existing designs and adds 31 new ones:\n6 pizzas, 4 food charms, 7 pies, 12 whole-color candies, wonton soup and duck platter.\n\nThe existing board, high-resolution Post-it pack, note editing, immediate clear,\nother sounds, font, saved notes/photos/layouts, Lara and other programs remain.\nPollux TV breathing animation and its existing local sprite are retained unchanged.\nOnly Cork Board JS/CSS, its new catalog fields/media and new manifest records\nchange. Actual changed files are backed up. No font prompt or restart is needed.\n\nThis installer also recognizes valid combinations of the earlier small fixes,\nfinds the Casey folder when this ZIP was extracted into a nested folder,\nand checks the files served by Casey on port 43187. It saves its results in\nCork Board Update Result.txt. After installation, press Ctrl+F5 in Casey.\n'
out=repo/'previews/Caseys-Room-Cork-Board-Revisions.zip'
with zipfile.ZipFile(out,'w')as z:
 for n,b in sorted(payload.items()):
  i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None and all(z.read(n)==b for n,b in payload.items())
print(json.dumps(dict(bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),newDesigns=31,totalDesigns=76)))

repair={n:payload[n]for n in ['Apply Cork Board Revisions.cmd','tools/corkboard/apply-revisions.mjs','updates/corkboard-revisions-v1/install.json','updates/corkboard-revisions-v1/assets/apps/corkboard.css']}
repair['INSTALLER-FIX.txt']=b'Extract this over the previous Cork Board revisions update, then run Apply Cork Board Revisions.cmd.\n\nThis merges the revisions while retaining Pollux\'s TV breathing animation. It recognizes valid earlier small-fix combinations\nand Windows line endings, finds Casey when the update is in a nested folder,\nand verifies the files served by the running Casey app. The updated CSS\nretains the animation and its existing local sprite path unchanged. It can reuse the full\nupdate payload from an immediate child folder.\n\nAfter it verifies the update, press Ctrl+F5 in the Casey browser page.\nThe result is saved in Cork Board Update Result.txt beside the command.\nIf it still does not change, send the contents of that result file.\n'
repair_path=repo/'previews/Caseys-Room-Cork-Board-Installer-Fix.zip'
with zipfile.ZipFile(repair_path,'w')as z:
 for name,b in sorted(repair.items()):
  i=zipfile.ZipInfo(name,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(repair_path)as z:assert z.testzip()is None and all(z.read(n)==b for n,b in repair.items())
print(json.dumps(dict(repairBytes=repair_path.stat().st_size,repairSha256=hashlib.sha256(repair_path.read_bytes()).hexdigest())))
