"""Check object-only scope, local-edit preservation and recoverable installs."""
from pathlib import Path
import argparse, hashlib, json, shutil, subprocess, zipfile

parser = argparse.ArgumentParser()
parser.add_argument('fixture', type=Path)
args = parser.parse_args()
repo = Path(__file__).resolve().parents[2]
root = args.fixture.resolve()
root.mkdir(parents=True, exist_ok=False)
base = '2917b7e3c44aacb5113004e4d36e71245f920248'
paths = ['assets/apps/simpom/objects.js', 'assets/apps/simpom/behaviors.js', 'assets/manifest.json']
originals = {n: subprocess.check_output(['git', 'show', base+':'+n], cwd=repo) for n in paths}
# Simulate unrelated newer installed entries and Pollux's added manifest record.
originals[paths[0]] = originals[paths[0]].replace(b'"price":1200', b'"price":1201', 1) + b'\n// Newer local object notes\n'
originals[paths[1]] += b'\n// Newer local animation notes\n'
manifest = json.loads(originals[paths[2]])
manifest['assets'].append(dict(path='assets/tamascape/audio/pollux-fixture.ogg', sha256='fixture', bytes=100, mime='audio/ogg'))
originals[paths[2]] = (json.dumps(manifest, indent=2)+'\n').encode()
for n, data in originals.items():
    p = root/n
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
protected = {'aim-local/server.mjs': b'NEWER TAVILY SERVER FIXTURE', 'assets/apps/tamascape.html': b'NEWER MOONLIT BEDROOM FIXTURE', 'aim-local/.env': b'PRIVATE TEST ONLY'}
for n, data in protected.items():
    p = root/n
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
with zipfile.ZipFile(repo/'previews/Caseys-Room-SimPom-Porcina-Food.zip') as z:
    z.extractall(root)
config = json.loads((root/'updates/simpom-porcina-v1/patch.json').read_text())
cmd = ['node', str(root/'tools/simpom-porcina/install.mjs'), str(root)]
media = [root/a['path'] for a in config['media']]
def assert_original():
    for n, data in {**originals, **protected}.items():
        assert (root/n).read_bytes() == data, n
    assert not any(p.exists() for p in media)

p = root/'updates/simpom-porcina-v1'/config['media'][0]['path']
good = p.read_bytes()
p.write_bytes(good+b'bad')
r = subprocess.run(cmd, capture_output=True, text=True)
assert r.returncode and 'Incomplete update' in r.stderr
assert_original()
p.write_bytes(good)
p = root/paths[0]
p.write_bytes(originals[paths[0]].replace(b'bee171bda37581a4d207220c', b'000000000000000000000000'))
r = subprocess.run(cmd, capture_output=True, text=True)
assert r.returncode and 'artwork differs' in r.stderr
p.write_bytes(originals[paths[0]])
assert_original()
script = f'''import {{install}} from {json.dumps((root/'tools/simpom-porcina/install.mjs').as_uri())};
try{{install({json.dumps(str(root))},{{failAfterWrites:5}});process.exitCode=9;}}catch(e){{if(!e.message.includes('Original files were restored'))throw e;}}'''
r = subprocess.run(['node', '--input-type=module', '-e', script], capture_output=True, text=True)
assert r.returncode == 0, r.stderr
assert_original()
# Existing media is reused byte-for-byte, and hash collisions are refused.
existing = media[0]
existing.parent.mkdir(parents=True, exist_ok=True)
existing.write_bytes(b'conflicting media fixture')
r = subprocess.run(cmd, capture_output=True, text=True)
assert r.returncode and 'hash-named media differs' in r.stderr
assert all((root/n).read_bytes() == data for n,data in originals.items())
existing.unlink()
existing.write_bytes((root/'updates/simpom-porcina-v1'/config['media'][0]['path']).read_bytes())
existing_mtime = existing.stat().st_mtime_ns
r = subprocess.run(cmd, capture_output=True, text=True)
assert r.returncode == 0, r.stderr
assert existing.stat().st_mtime_ns == existing_mtime
print(r.stdout)
parse = lambda b: json.JSONDecoder().raw_decode(b.decode().split('=', 1)[1].lstrip())[0]
for n in paths[:2]:
    before, after = parse(originals[n]), parse((root/n).read_bytes())
    if isinstance(before, list):
        assert len(before) == len(after) == 127
        assert [o for o in before if o['id'] != config['id']] == [o for o in after if o['id'] != config['id']]
        old = next(o for o in before if o['id'] == config['id'])
        new = next(o for o in after if o['id'] == config['id'])
        old['layers'] = config['layers']
        old['sounds']['fridge_c_running']['loop'] = True
        assert old == new
    else:
        assert {k:v for k,v in before.items() if k != config['id']} == {k:v for k,v in after.items() if k != config['id']}
    # Exact original bytes outside the target entry, including newer comments.
    old_text, new_text = originals[n].decode(), (root/n).read_text()
    d = json.JSONDecoder()
    def strip_entry(text):
        if 'objects' in n:
            import re
            match = re.search(r'"id"\s*:\s*"42c078b3"', text)
            start = text.rfind('{', 0, match.start())
        else:
            start = text.index('{', text.index('"42c078b3":')+len('"42c078b3":'))
        _, end = d.raw_decode(text[start:])
        return text[:start]+'ENTRY'+text[start+end:]
    assert strip_entry(old_text) == strip_entry(new_text)
installed_manifest = json.loads((root/paths[2]).read_text())
assert installed_manifest['references'] == manifest['references']
assert installed_manifest['assets'][:len(manifest['assets'])] == manifest['assets']
for n, data in protected.items():
    assert (root/n).read_bytes() == data
for asset in config['media']:
    assert hashlib.sha256((root/asset['path']).read_bytes()).hexdigest() == asset['sha256']
snap = {n:(root/n).read_bytes() for n in paths}
count = len(list((root/'_migration-backups').iterdir()))
r = subprocess.run(cmd, capture_output=True, text=True)
assert r.returncode == 0 and 'already installed' in r.stdout
assert len(list((root/'_migration-backups').iterdir())) == count
assert all((root/n).read_bytes() == data for n,data in snap.items())
report = dict(other126ObjectsUnchanged=True, otherBehaviorsUnchanged=True,
              exactBytesOutsidePorcinaPreserved=True, newerTamaAndTavilyPreserved=True,
              privateFilesUnchanged=True, originalManifestEntriesPreserved=True,
              payloadCorruptionRefused=True, unfamiliarSpritesRefused=True,
              failedWritesRolledBack=True, existingMediaReusedWithoutOverwrite=True,
              conflictingMediaRefused=True, idempotent=True, mediaHashesVerified=len(media))
(root.parent/'installer-checks.json').write_text(json.dumps(report, indent=2)+'\n')
print(json.dumps(report))
