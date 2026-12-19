"""Register the queued cutouts, supplied selection tray, and discard clip unchanged."""
from pathlib import Path
from PIL import Image
from scipy import ndimage
import numpy as np,json,hashlib
repo=Path(__file__).resolve().parents[2];here=Path(__file__).resolve().parent;pending=Path('/workspace/corkboard-pending/food-pin-assets');new=[]
def register(p,kind,mime):
 b=p.read_bytes();sha=hashlib.sha256(b).hexdigest();dest=f'assets/corkboard/{kind}/{sha[:24]}{p.suffix.lower()}';target=repo/dest;target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists():assert target.read_bytes()==b
 else:target.write_bytes(b)
 f=dict(path=dest,sha256=sha,bytes=len(b),mime=mime)
 if not any(r['path']==dest for r in new):new.append(f)
 return '/'+dest
app_path=repo/'assets/apps/corkboard.json';app=json.loads(app_path.read_text());data=json.loads((pending/'sprites.json').read_text());urls={r['path']:register(pending/r['path'],'images','image/png')for r in data['sheets']};added=[dict(d,src=urls[d['src']])for d in data['decorations']]
p=Path('/workspace/generated_images/exec-1fed1249-088c-4418-abc2-fecddb099f6f.png');src=register(p,'images','image/png');im=Image.open(p);assert im.mode=='RGBA';alpha=np.asarray(im.getchannel('A'));labels,n=ndimage.label(alpha>100);sizes=np.bincount(labels.ravel());ids=[i for i in range(1,len(sizes))if sizes[i]>10000];assert len(ids)==2;parts=[]
for i in ids:
 y,x=np.where(labels==i);parts.append((int(x.min()),int(y.min()),int(x.max()),int(y.max())))
for name,(l,t,r,b)in zip(['Wonton soup','Peking duck platter'],sorted(parts)):
 l=max(0,l-6);t=max(0,t-6);r=min(im.width,r+7);b=min(im.height,b+7);added.append(dict(id=name.lower().replace(' ','-'),name=name,group='Meals',src=src,rect=[l,t,r-l,b-t],size=85))
assert len(added)==31 and len({d['id']for d in added})==31
known={d['id']for d in app['decorations']}
for d in added:
 if d['id']in known:assert d==next(x for x in app['decorations']if x['id']==d['id'])
 else:app['decorations'].append(d)
app['pinPickerArt']=register(Path('/workspace/corkboard-inputs/pin-selector/Untitled design (3).png'),'images','image/png');app['discardSound']=register(Path('/workspace/corkboard-inputs/discard-sound/sped_up_0.5s.mp3'),'audio','audio/mpeg');assert len(app['decorations'])==76
app_path.write_text(json.dumps(app,indent=2)+'\n');(here/'revisions-media.json').write_text(json.dumps(new,indent=2)+'\n')
for filename,key in [(here/'media.json',None),(repo/'assets/manifest.json','assets')]:
 data=json.loads(filename.read_text());rows=data[key]if key else data
 for f in new:
  same=[r for r in rows if r['path']==f['path']]
  if same:assert same==[f]
  else:rows.append(f)
 filename.write_text(json.dumps(data,indent=2)+'\n')
print(json.dumps(dict(existingDesigns=45,addedDesigns=31,totalDesigns=76,newMedia=len(new))))
