from pathlib import Path
import json,hashlib,subprocess,zipfile
repo=Path(__file__).resolve().parents[2];here=Path(__file__).resolve().parent;base='9516db03685c757a4321b6fb8dc32c7be5759471';before=subprocess.check_output(['git','show',base+':assets/apps/corkboard.js'],cwd=repo).decode();after=(repo/'assets/apps/corkboard.js').read_text();patches=[]
for old,new in [("const noteCanvas=make('canvas');noteSource.append(noteCanvas);","const noteCanvas=make('canvas'),noteArt=new Image();noteCanvas.style.imageRendering='auto';noteSource.append(noteCanvas);"),("drawIcons(art);}if(config.font)","drawIcons(art);}if(config.postItArt){noteArt.src=config.postItArt;await noteArt.decode();}if(config.font)")]:
 assert before.count(old)==1 and after.count(new)==1;patches.append(dict(before=old,after=new))
def draw(s):return s[s.index('function drawPad(){'):s.index('\nfunction drawPhotoPin')]
patches.append(dict(before=draw(before),after=draw(after)))
for p in patches:before=before.replace(p['before'],p['after'])
assert before==after
app=json.loads((repo/'assets/apps/corkboard.json').read_text());media=next(f for f in json.loads((here/'media.json').read_text())if f['path']=='assets/corkboard/images/a3d98abbd96c7786baad810c.png');assert app['postItArt']=='/'+media['path'];spec=dict(patches=patches,media=media,paperLuma=app['postItPaperLuma']);(here/'sharp-postits-install.json').write_text(json.dumps(spec,indent=2)+'\n')
payload={n:(repo/n).read_bytes()for n in ['Sharpen Cork Board Post-its.cmd','tools/corkboard/sharpen-postits.mjs']};payload['updates/corkboard-sharp-postits/install.json']=(here/'sharp-postits-install.json').read_bytes();payload['updates/corkboard-sharp-postits/'+media['path']]=(repo/media['path']).read_bytes();assert len(payload['updates/corkboard-sharp-postits/'+media['path']])==media['bytes']
payload['SHARP-POST-ITS.txt']=b'Extract into the existing Casey folder. Run Sharpen Cork Board Post-its.cmd, then reload Casey.\n\nThe shelf pack now uses a regenerated 1254 x 1254 PNG instead of an enlarged\n219 x 215 crop. All five colors use the new art. The shelf size and position,\nboard, controls, click sounds, note editing, immediate clear, saved notes and\nphotos, fonts, Lara and other programs are retained.\n\nOnly the Post-it renderer, two Cork Board config fields, the new PNG and its\nnew manifest record change. Actual previous files are backed up. No font\nselection or launcher restart is needed.\n'
out=repo/'previews/Caseys-Room-Cork-Board-Sharp-Post-its.zip'
with zipfile.ZipFile(out,'w')as z:
 for n,b in sorted(payload.items()):
  i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None and all(z.read(n)==b for n,b in payload.items())
print(json.dumps(dict(bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest())))
