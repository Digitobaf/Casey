from pathlib import Path
import hashlib, json, zipfile

repo = Path(__file__).resolve().parents[2]
here = Path(__file__).resolve().parent
config = json.loads((here / 'patch.json').read_text())
files = {n: (repo / n).read_bytes() for n in [
    'Apply SimPom Porcina Food.cmd', 'tools/simpom-porcina/install.mjs']}
files['SIMPOM-PORCINA.txt'] = (here / 'README.txt').read_bytes()
files['updates/simpom-porcina-v1/patch.json'] = (here / 'patch.json').read_bytes()
for asset in config['media']:
    data = (repo / asset['path']).read_bytes()
    assert hashlib.sha256(data).hexdigest() == asset['sha256']
    files['updates/simpom-porcina-v1/' + asset['path']] = data
out = repo / 'previews/Caseys-Room-SimPom-Porcina-Food.zip'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    for name, data in sorted(files.items()):
        info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
        info.external_attr = 0o100644 << 16
        archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
with zipfile.ZipFile(out) as archive:
    assert archive.testzip() is None
    assert all(archive.read(n) == b for n, b in files.items())
print(json.dumps(dict(bytes=out.stat().st_size, sha256=hashlib.sha256(out.read_bytes()).hexdigest(), media=len(config['media']))))
