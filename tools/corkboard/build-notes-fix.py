from pathlib import Path
import hashlib,json,zipfile
repo=Path(__file__).resolve().parents[2]
payload={n:(repo/n).read_bytes()for n in ['Fix Cork Board Notes.cmd','tools/corkboard/fix-notes.mjs']}
payload['CORK-BOARD-NOTES-FIX.txt']=b'Extract into the existing Casey folder. Run Fix Cork Board Notes.cmd, then reload Casey.\n\nDouble-click a placed Post-it to edit its text. Drag still moves it.\nThe egg man and Clear Board now clear immediately, without confirmation.\n\nOnly the affected lines of the installed Cork Board JS are patched.\nActual installed artwork, other code, HTML, loader, metadata, fonts,\nother programs and saved photos/notes/layouts are retained.\nThe actual previous JS is backed up under _migration-backups.\nNo font selection or launcher restart is needed.\n'
out=repo/'previews/Caseys-Room-Cork-Board-Notes-Fix.zip'
with zipfile.ZipFile(out,'w')as z:
 for n,b in sorted(payload.items()):
  i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(out)as z:assert z.testzip()is None and all(z.read(n)==b for n,b in payload.items())
print(json.dumps(dict(bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),onlyInstalledCorkBoardJsPatched=True)))
