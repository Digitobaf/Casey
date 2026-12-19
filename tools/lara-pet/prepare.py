"""Import the referenced v3 sheets/sounds locally; publish only hashed-URL metadata."""
from pathlib import Path
from PIL import Image
import argparse,hashlib,json
parser=argparse.ArgumentParser();parser.add_argument('source',type=Path);args=parser.parse_args();src=args.source.resolve();repo=Path(__file__).resolve().parents[2];m=json.loads((src/'lara-manifest.json').read_text());assert m['version']==3
names={v['sheet']for move in m['moves'].values()for v in move['views'].values()}
for move in m['moves'].values():
 for v in move['views'].values():
  assert Image.open(src/v['sheet']).size==(v['frame_w']*v['frame_count'],v['frame_h'])
  assert sum(p['frames']for p in v['parts'])==v['frame_count']
  if v.get('gripAnchor'):assert len(v['gripAnchor']['per_frame'])==v['frame_count']
  for p in v['parts']:
   assert len(p['root_motion_px_per_frame'])==p['frames']and all(len(x)==2 for x in p['root_motion_px_per_frame'])
   for s in p['sounds']:names.update(s['files'])
records=[];mapping={}
for name in sorted(names):
 source=src/name;b=source.read_bytes();sha=hashlib.sha256(b).hexdigest();kind='images'if source.suffix=='.png'else'audio';target='assets/lara/'+kind+'/'+sha[:24]+source.suffix;dest=repo/target;dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists():assert dest.read_bytes()==b
 else:dest.write_bytes(b)
 mapping[name]='/'+target;records.append(dict(source=name,path=target,sha256=sha,bytes=len(b),mime='image/png'if kind=='images'else'audio/mpeg'))
for move in m['moves'].values():
 for v in move['views'].values():
  v['sheet']=mapping[v['sheet']]
  for p in v['parts']:
   for s in p['sounds']:s['files']=[mapping[n]for n in s['files']]
(repo/'assets/apps/lara-manifest.json').write_text(json.dumps(m,separators=(',',':'))+'\n');(Path(__file__).parent/'media.json').write_text(json.dumps(records,indent=2)+'\n');print(json.dumps(dict(moves=len(m['moves']),views=sum(len(v['views'])for v in m['moves'].values()),media=len(records),bytes=sum(a['bytes']for a in records))))
