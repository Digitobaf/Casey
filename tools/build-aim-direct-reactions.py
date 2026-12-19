"""Package the small installer; never ship replacement profiles or a server."""
from pathlib import Path
import hashlib, json, zipfile

repo = Path(__file__).resolve().parents[1]
files = {name:(repo/name).read_bytes() for name in [
    'Apply Abby and Mercer Direct Reactions.cmd', 'tools/aim-direct-reactions.mjs']}
files['ABBY-MERCER-DIRECT-REACTIONS.txt'] = (repo/'tools/AIM-DIRECT-REACTIONS.txt').read_bytes()
target = repo/'previews/Caseys-Room-Abby-Mercer-Direct-Reactions.zip'
with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    for name, data in sorted(files.items()):
        entry = zipfile.ZipInfo(name, date_time=(1980,1,1,0,0,0))
        entry.external_attr = 0o100644 << 16
        archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
with zipfile.ZipFile(target) as archive:
    assert archive.testzip() is None
    assert all(archive.read(name) == data for name,data in files.items())
print(json.dumps(dict(path=str(target), bytes=target.stat().st_size,
                     sha256=hashlib.sha256(target.read_bytes()).hexdigest())))
