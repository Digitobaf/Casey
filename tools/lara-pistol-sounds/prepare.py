"""Apply only the supplied pistol cues; retain all other v3 metadata and URLs."""
from pathlib import Path
import argparse,hashlib,json,zipfile,copy
repo=Path(__file__).resolve().parents[2];here=Path(__file__).resolve().parent
parser=argparse.ArgumentParser();parser.add_argument('handoff',type=Path);args=parser.parse_args()
p=repo/'assets/apps/lara-manifest.json';original=json.loads(p.read_text());updated=copy.deepcopy(original);media_path=repo/'tools/lara-pet/media.json';media=json.loads(media_path.read_text());records=[];patches=[]
with zipfile.ZipFile(args.handoff)as z:
 handoff=json.loads(z.read('lara-manifest.json'));assert handoff['version']==original['version']==3
 for move,frame,name,file in [('pistols_draw',5,'LARA_DRAW','009_LARA_DRAW.mp3'),('pistols_fire',0,'LARA_FIRE','011_LARA_FIRE.mp3'),('pistols_holster',8,'LARA_HOLSTER','010_LARA_HOLSTER.mp3')]:
  source='sounds/mp3/'+file;b=z.read(source);sha=hashlib.sha256(b).hexdigest();target='assets/lara/audio/'+sha[:24]+'.mp3';dest=repo/target
  if dest.exists():assert dest.read_bytes()==b
  else:dest.write_bytes(b)
  record=dict(source=source,path=target,sha256=sha,bytes=len(b),mime='audio/mpeg');records.append(record)
  if not any(f['path']==target for f in media):media.append(record)
  for view in ['side','front','back']:
   v=updated['moves'][move]['views'][view];parts=v['parts'];assert len(parts)==1 and frame<parts[0]['frames'];assert handoff['moves'][move]['views'][view]['parts'][0]['sounds']==[dict(frame=frame,name=name,files=[source])]
   cue=dict(frame=frame,name=name,files=['/'+target]);assert parts[0]['sounds']in[[],[cue]];parts[0]['sounds']=[cue];patches.append(dict(move=move,view=view,frames=parts[0]['frames'],loop=parts[0]['loop'],sounds=[cue]))
# Exact semantic scope: only the nine pistol sounds arrays may differ.
check=copy.deepcopy(updated)
for patch in patches:check['moves'][patch['move']]['views'][patch['view']]['parts'][0]['sounds']=original['moves'][patch['move']]['views'][patch['view']]['parts'][0]['sounds']
assert check==original
p.write_text(json.dumps(updated,separators=(',',':'))+'\n');media_path.write_text(json.dumps(media,indent=2)+'\n')
(here/'patch.json').write_text(json.dumps(dict(version=1,patches=patches,media=records),indent=2)+'\n')
print(json.dumps(dict(pistolCueArrays=len(patches),newClips=len(records),allOtherMetadataUnchanged=True)))
