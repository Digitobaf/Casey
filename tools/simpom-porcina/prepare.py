"""Adapt Pollux's source layers to the existing base-then-overlay compositor."""
from pathlib import Path
from PIL import Image
import copy, hashlib, io, json, subprocess

repo = Path(__file__).resolve().parents[2]
app = repo / 'assets/apps/simpom'
here = Path(__file__).resolve().parent
reference = json.loads((here / 'reference-object.json').read_text())
parse = lambda name: json.loads((app / name).read_text().split('=', 1)[1].strip().rstrip(';'))
obj = next(o for o in parse('objects.js') if o['id'] == '42c078b3')
layers = copy.deepcopy(reference['layers'])
media = {app / src for layer in layers.values() for src in layer['views'].values()}
occlusion = []
for view in ['SE', 'SW']:
    opened = Image.open(app / obj['sprites']['5'][view]).convert('RGBA')
    food = Image.open(app / layers['0']['views'][view]).convert('RGBA')
    for step in range(1, 5):
        current = Image.open(app / obj['sprites'][str(step)][view]).convert('RGBA')
        shelf = Image.open(app / layers[str(step)]['views'][view]).convert('RGBA')
        # The stationary interior is pixel-identical across the native door
        # states. A changed pixel beneath interior food is the moving door.
        # Restore only those covered pixels, using the original sprite bytes.
        restore = Image.new('RGBA', current.size)
        count = 0
        for y in range(current.height):
            for x in range(current.width):
                if food.getpixel((x, y))[3] and current.getpixel((x, y)) != opened.getpixel((x, y)):
                    assert current.getpixel((x, y))[3] == 255, (view, step, x, y)
                    restore.putpixel((x, y), current.getpixel((x, y)))
                    count += 1
        restore.alpha_composite(shelf)
        output = io.BytesIO()
        restore.save(output, format='PNG', optimize=True)
        data = output.getvalue()
        digest = hashlib.sha256(data).hexdigest()
        target = app / ('assets/images/' + digest[:24] + '.png')
        if target.exists():
            assert target.read_bytes() == data
        else:
            target.write_bytes(data)
        media.add(target)
        layers[str(step)]['views'][view] = target.relative_to(app).as_posix()
        left, top, right, bottom = restore.getbbox()
        layers[str(step)]['bbox'][view] = dict(x=left, y=top, width=right-left, height=bottom-top)
        occlusion.append(dict(view=view, step=step, restoredDoorPixels=count))
records = [dict(path=p.relative_to(repo).as_posix(), mime='image/png',
                sha256=hashlib.sha256(p.read_bytes()).hexdigest(), bytes=p.stat().st_size)
           for p in sorted(media)]
config = dict(id=obj['id'], sprites=obj['sprites'], canvas=obj['canvas'], layers=layers, media=records)
(here / 'patch.json').write_text(json.dumps(config, indent=2) + '\n')
script = '''import fs from 'node:fs';import {patchSource} from './tools/simpom-porcina/install.mjs';
const config=JSON.parse(fs.readFileSync('tools/simpom-porcina/patch.json','utf8'));
for(const kind of ['objects','behaviors']){const p='assets/apps/simpom/'+kind+'.js';fs.writeFileSync(p,patchSource(fs.readFileSync(p,'utf8'),kind,config));}'''
subprocess.run(['node', '--input-type=module', '-e', script], cwd=repo, check=True)
manifest_path = repo / 'assets/manifest.json'
manifest = json.loads(manifest_path.read_text())
known = {a['path']: a for a in manifest['assets']}
for record in records:
    if record['path'] in known:
        assert known[record['path']] == record
    else:
        manifest['assets'].append(record)
manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps(dict(media=len(records), doorOcclusion=occlusion)))
