"""Build a selective font update; the owner's original font files import locally."""
from pathlib import Path
import difflib,hashlib,json,subprocess,zipfile
repo=Path(__file__).resolve().parents[2];p=repo/'updates/corkboard-fonts-v1/patches.json';spec=json.loads(p.read_text());base='6f70847';spec['base']=base;spec['files']=[]
for name in ['assets/apps/corkboard.js','assets/apps/corkboard.css']:
 before=subprocess.check_output(['git','show',base+':'+name],cwd=repo).decode();after=(repo/name).read_text();a=before.splitlines(keepends=True);b=after.splitlines(keepends=True);changes=[]
 for group in difflib.SequenceMatcher(None,a,b,autojunk=False).get_grouped_opcodes(1):
  old=''.join(a[group[0][1]:group[-1][2]]);new=''.join(b[group[0][3]:group[-1][4]]);assert old and new and before.count(old)==after.count(new)==1;changes.append({'before':old,'after':new})
 check=before
 for c in changes:check=check.replace(c['before'],c['after'])
 assert check==after;spec['files'].append({'path':name,'changes':changes})
p.write_text(json.dumps(spec,indent=2)+'\n');names=['Add Cork Board Fonts.cmd','tools/corkboard/add-note-fonts.mjs','tools/corkboard/apply-revisions.mjs','updates/corkboard-fonts-v1/patches.json'];payload={n:(repo/n).read_bytes()for n in names};payload['NOTE-FONTS.txt']=b'Extract into the existing Casey folder. Put TheScore.woff2 and SilenceBear.woff2 in a fonts folder beside this command (or leave them in Downloads). Run Add Cork Board Fonts.cmd, then Ctrl+F5 in Casey.\n\nOnly note-font snippets, the two local font files and their manifest records are added. Existing note text, layout, TV animation, artwork, other apps and browser storage are preserved. Actual prior files are backed up. Unknown editor variants stop before writing.\n\nWhile editing a Post-it, Aa cycles Webcomic, TheScore and SilenceBear. Each note remembers its own choice. Existing notes keep Webcomic. The added fonts display all caps; SilenceBear uses its designed dot for zero. No right-click command changes.\n'
out=repo/'previews/Caseys-Room-Cork-Board-Fonts.zip'
with zipfile.ZipFile(out,'w')as z:
 for name,b in sorted(payload.items()):
  i=zipfile.ZipInfo(name,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None and all(z.read(n)==b for n,b in payload.items())
print({'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'fontBinariesIncluded':False})
