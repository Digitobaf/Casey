from pathlib import Path
import hashlib, json, zipfile

repo = Path(__file__).resolve().parents[2]
here = Path(__file__).resolve().parent
config = json.loads((here / 'update.json').read_text())
files = {n: (repo / n).read_bytes() for n in [
    'Apply SimPom Background Audio.cmd', 'tools/simpom-background-audio/install.mjs', 'tools/simpom-background-audio/patch.mjs']}
files['SIMPOM-BACKGROUND-AUDIO.txt'] = (here / 'README.txt').read_bytes()
files['updates/simpom-background-audio-v1/update.json'] = (here / 'update.json').read_bytes()
files['updates/simpom-background-audio-v1/code-patches.json'] = (here / 'code-patches.json').read_bytes()
for asset in config['media']:
    data = (repo / asset['path']).read_bytes()
    assert hashlib.sha256(data).hexdigest() == asset['sha256']
    files['updates/simpom-background-audio-v1/' + asset['path']] = data
out = repo / 'previews/Caseys-Room-SimPom-Background-Audio.zip'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    for name, data in sorted(files.items()):
        info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
        info.external_attr = 0o100644 << 16
        archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
with zipfile.ZipFile(out) as archive:
    assert archive.testzip() is None
    assert all(archive.read(n) == b for n, b in files.items())
print(json.dumps(dict(bytes=out.stat().st_size, sha256=hashlib.sha256(out.read_bytes()).hexdigest(), media=len(config['media']))))
