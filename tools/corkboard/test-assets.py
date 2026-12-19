"""Check all approved objects, immutable source bytes and their independent display rectangles."""
from pathlib import Path
from PIL import Image
from scipy import ndimage
import argparse,json,hashlib
import numpy as np
repo=Path(__file__).resolve().parents[2];parser=argparse.ArgumentParser();parser.add_argument('source_dir',type=Path);parser.add_argument('--extra-source-dir',type=Path,action='append',default=[]);parser.add_argument('--extra-source',type=Path,action='append',default=[]);parser.add_argument('--board-image',type=Path);args=parser.parse_args();m=json.loads((repo/'assets/apps/corkboard.json').read_text());records=json.loads((Path(__file__).parent/'media.json').read_text());source_hashes={hashlib.sha256(p.read_bytes()).hexdigest()for p in args.source_dir.glob('*.png')};source_hashes.add(hashlib.sha256(args.board_image.read_bytes()).hexdigest())if args.board_image else None;source_hashes.update(hashlib.sha256(p.read_bytes()).hexdigest()for d in args.extra_source_dir for p in d.glob('*.png'));source_hashes.update(hashlib.sha256(p.read_bytes()).hexdigest()for p in args.extra_source);assert m['board']and len(m['decorations'])==76 and len({d['id']for d in m['decorations']})==76
assert len([d for d in m['decorations']if d['group']=='Gummy bears'])==11;assert not any('white'in d['name'].lower()for d in m['decorations']if d['group']=='Gummy bears')
for f in records:
 b=(repo/f['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==f['sha256']and len(b)==f['bytes']
 if '/'+f['path']==m.get('postItArt'):assert min(Image.open(repo/f['path']).size)>=1000
 elif f['mime']=='image/png':assert f['sha256']in source_hashes,f['path']
for src in dict.fromkeys(d['src']for d in m['decorations']):
 ds=[d for d in m['decorations']if d['src']==src];im=Image.open(repo/src.lstrip('/'));alpha=np.asarray(im.getchannel('A'));labels,n=ndimage.label(alpha>100);counts=np.bincount(labels.ravel());large={int(i)for i in np.where(counts>4000)[0]if i};assert len(large)==len(ds)
 used=set()
 for d in ds:
  l,t,w,h=d['rect'];assert min(l,t)>=0 and min(w,h)>0 and l+w<=im.width and t+h<=im.height
  present=large.intersection(int(i)for i in np.unique(labels[t:t+h,l:l+w]));assert len(present)==1,(d['name'],present);ident=present.pop();assert ident not in used;used.add(ident);ys,xs=np.where(labels==ident);assert l<=xs.min()and t<=ys.min()and l+w>xs.max()and t+h>ys.max(),d['name']
 assert used==large
board=(repo/m['board'].lstrip('/')).read_bytes();assert board==(args.board_image or args.source_dir/'Untitled Design (2).png').read_bytes()
report=dict(all76DecorationsPresent=True,nonwhiteBearsOnly=True,independentCompleteCutoutsWithoutAdjacentFragments=True,allApprovedPngBytesUnchanged=True,exactFinalBoardPng=True,allMediaHashesVerified=True);(Path(__file__).parent/'asset-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
