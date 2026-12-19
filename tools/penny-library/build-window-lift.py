from pathlib import Path
import zipfile,hashlib
repo=Path(__file__).resolve().parents[2];source=repo/'previews/Caseys-Room-Penny-Library-Resize.zip';dest=repo/'previews/Caseys-Room-Penny-Library-Window-Lift.zip';entries={}
with zipfile.ZipFile(source) as z:
 for name in z.namelist():
  if name=='Resize Penny Library.cmd':entries['Lift Penny Library Window.cmd']=(repo/'Lift Penny Library Window.cmd').read_bytes()
  elif name=='PENNY-LIBRARY-RESIZE.txt':entries['PENNY-LIBRARY-LIFT.txt']=(repo/'tools/penny-library/LIFT-README.txt').read_bytes()
  else:entries[name]=z.read(name)
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for name,data in sorted(entries.items()):z.writestr(name,data)
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None
 for name,data in entries.items():assert z.read(name)==data
print('Window-lift update:',dest.stat().st_size,'bytes; verified')
