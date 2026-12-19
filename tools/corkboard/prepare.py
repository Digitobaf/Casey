"""Register the user's approved PNGs unchanged; rectangles select individual decorations at draw time."""
from pathlib import Path
from PIL import Image
import argparse,json,hashlib,zipfile,re
import numpy as np
from scipy import ndimage
repo=Path(__file__).resolve().parents[2];here=Path(__file__).resolve().parent
parser=argparse.ArgumentParser();parser.add_argument('source_dir',type=Path);parser.add_argument('--fontzip',type=Path,required=True);parser.add_argument('--drop-sound',type=Path,required=True);parser.add_argument('--post-it-art',type=Path);parser.add_argument('--post-it-paper-luma',type=float,default=199);parser.add_argument('--board-image',type=Path);parser.add_argument('--click-sounds',type=Path,required=True,help='Extracted house.mp3 and paper.mp3');args=parser.parse_args();records=[];decorations=[]
def asset(source,kind,mime,private=False):
 b=source.read_bytes();sha=hashlib.sha256(b).hexdigest();dest=f'assets/corkboard/{kind}/{sha[:24]}{source.suffix.lower()}';p=repo/dest;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
 rec=dict(path=dest,sha256=sha,bytes=len(b),mime=mime)
 if not private:records.append(rec)
 return '/'+dest,rec
def source(time):return args.source_dir/('ChatGPT Image Dec 6, 2026, '+time+' AM.png')
sheets=[('Ceramic stars','03_22_35',3,2,['Red-lipped star','Purple-lipped star','Green-lipped star','Tilted purple star','Little red star','Tilted green star']),('Plaid buttons','03_21_34',3,2,['Rose plaid button','Cream tartan button','Burgundy tartan button','Turquoise gingham button','Red and blue plaid button','Brown plaid button']),('Gummy bears','03_21_22',4,3,['Pale pink bear','Lime bear','Orange bear','Black bear','Turquoise bear','Ruby bear','Yellow bear','Clear bear','Purple bear','Lavender bear','Rose bear']),('Rabbits','03_22_15',2,1,['Peach-star rabbit','Blue-star rabbit']),('Pancakes','03_22_09',2,1,['Heart pancake','Round pancake']),('Apple buttons','03_21_50',3,3,['Green plaid apple','Red tartan apple','Green tartan apple','Floral apple','Burgundy apple','Red-flower apple','Gingham apple']),('Sugary candy','03_22_00',3,2,['Pink sugar heart','Blue sugar heart','Yellow-green sugar heart','Lavender sugar star','Yellow-green sugar star','Peach sugar star']),('Cereal','03_20_57',1,1,['Blue cereal bowl with pink spoon']),('Cereal','03_20_33',1,1,['Red cereal bowl with cream spoon'])]
def object_rectangles(im,row_counts):
 labels,n=ndimage.label(np.asarray(im.getchannel('A'))>100);sizes=np.bincount(labels.ravel());ids=[int(i)for i in np.where(sizes>4000)[0]if i];assert len(ids)==sum(row_counts)
 found=[]
 for ident in ids:
  y,x=np.where(labels==ident);found.append((ident,(int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1))))
 found.sort(key=lambda v:v[1][1]);ordered=[];offset=0
 for count in row_counts:ordered.extend(sorted(found[offset:offset+count],key=lambda v:v[1][0]));offset+=count
 rects=[]
 for ident,(l,t,r,b)in ordered:
  l=max(0,l-2);t=max(0,t-2);r=min(im.width,r+2);b=min(im.height,b+2)
  assert not any(other!=ident and np.any(labels[t:b,l:r]==other)for other in ids),'Source rectangles must not include another decoration.'
  rects.append([l,t,r-l,b-t])
 return rects
for group,time,cols,rows,names in sheets:
 p=source(time);im=Image.open(p);assert im.mode=='RGBA';src,_=asset(p,'images','image/png');row_counts=[cols]*(rows-1)+[len(names)-cols*(rows-1)];rects=object_rectangles(im,row_counts)
 for name,rect in zip(names,rects):decorations.append(dict(id=re.sub('[^a-z0-9]+','-',name.lower()).strip('-'),name=name,group=group,src=src,rect=rect,size=85 if group=='Cereal' else 68))
# Measured connected-component bounds from the final three-nugget sheet. The rectangles contain no adjacent nugget pixels.
ng=source('03_21_11');src,_=asset(ng,'images','image/png')
for name,rect in [('Upright dino nugget',[21,140,454,543]),('Long-neck dino nugget',[657,147,732,386]),('Stegosaurus nugget',[416,580,630,393])]:decorations.append(dict(id=re.sub('[^a-z0-9]+','-',name.lower()),name=name,group='Dino nuggets',src=src,rect=rect,size=85))
board_source=args.board_image or args.source_dir/'Untitled Design (2).png';board,boardrec=asset(board_source,'images','image/png');assert Image.open(board_source).size==(1529,1029)
with zipfile.ZipFile(args.fontzip)as z:
 b=z.read('Webcomic.ttf');sha=hashlib.sha256(b).hexdigest();dest=f'assets/corkboard/fonts/{sha[:24]}.ttf';p=repo/dest;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
 font='/'+dest;fontrec=dict(path=dest,sha256=sha,bytes=len(b),mime='font/ttf',source='Webcomic.ttf');(here/'local-font.json').write_text(json.dumps(fontrec,indent=2)+'\n')
drop,_=asset(args.drop_sound,'audio','audio/mpeg')
config=dict(version=1,width=1530,height=1030,board=board,font=font,dropSound=drop,decorations=decorations);assert len(decorations)==45 and len({d['id']for d in decorations})==45
config['postItRect']=[1214,418,219,215]if args.board_image else[1234,458,182,179]
config['houseSound'],_=asset(args.click_sounds/'house.mp3','audio','audio/mpeg');config['postItSound'],_=asset(args.click_sounds/'paper.mp3','audio','audio/mpeg')
if args.post_it_art:config['postItArt'],_=asset(args.post_it_art,'images','image/png');config['postItPaperLuma']=args.post_it_paper_luma
(repo/'assets/apps/corkboard.json').write_text(json.dumps(config,indent=2)+'\n');(here/'media.json').write_text(json.dumps(records,indent=2)+'\n')
p=repo/'assets/manifest.json';m=json.loads(p.read_text());known={r['path']:r for r in m['assets']}
for r in records:
 if r['path']in known:assert r==known[r['path']]
 else:m['assets'].append(r)
for n in ['assets/apps/corkboard.js','assets/apps/corkboard.css','assets/apps/corkboard.json']:
 if n not in m['apps']:m['apps'].append(n)
p.write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(dict(approvedDecorations=len(decorations),boardSha256=boardrec['sha256'],publicMediaFiles=len(records),sourcePixelsUnchanged=True)))
