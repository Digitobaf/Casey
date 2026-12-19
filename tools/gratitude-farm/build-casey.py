"""Externalize the reviewed private farm into a small same-origin Casey app."""
from pathlib import Path
import argparse,base64,copy,hashlib,json,re,zipfile,os
parser=argparse.ArgumentParser();parser.add_argument('--farm',type=Path,default=Path('/workspace/gratitude-day-sequence/preview/Gratitude-Farm.html'));parser.add_argument('--ui-zip',type=Path,default=Path('/workspace/attachments/06991566-8a08-4b1e-aa55-d3c589d70a98/gfarm_part3_ui.zip'));args=parser.parse_args()
repo=Path(__file__).resolve().parents[2];root=repo/'tools/gratitude-farm';source=args.farm;raw=source.read_text();data=json.loads(raw.split('const DATA=',1)[1].split(';</script>',1)[0]);spec=json.loads((root/'day-sequence/sources.json').read_text());original=copy.deepcopy(data);records={};hints={}
for r in [*spec['images'].values(),*spec['audio'].values(),*spec['calmAnimals']['frames'].values(),spec['boot']]:hints[r['sha256']]={'zipEntry':r['path']}
for r in [*spec['looseAudio'].values(),spec['wateringRecording'],{**spec['pickupRecording'],'name':'btn_feeding_chicken_short.mp4'},data['titleRecording'],data['gameplayRecording']]:hints[r['sha256']]={'name':r['name']}
for r in spec['bundledImages'].values():hints[r['sha256']]={'bundled':'tools/gratitude-farm/day-sequence/'+r['path']}
by_name={}
for p in Path('/workspace/attachments').glob('*/*'):
 if p.is_file():by_name.setdefault(p.name,[]).append(p)
def media(b,mime,preload=False,extra=None):
 h=hashlib.sha256(b).hexdigest();ext={'image/png':'png','audio/ogg':'ogg','audio/mpeg':'mp3','audio/wav':'wav','video/mp4':'mp4','application/octet-stream':'bin'}[mime];kind='images'if mime.startswith('image/')else'audio'if mime.startswith('audio/')else'video'if mime.startswith('video/')else'data';name='assets/gratitude-farm/'+kind+'/'+h[:24]+'.'+ext;p=repo/name;p.parent.mkdir(parents=True,exist_ok=True)
 if not p.exists():
  origin=None;hint=hints.get(h,{})
  for candidate in by_name.get(hint.get('name',''),[]):
   if candidate.stat().st_size==len(b)and hashlib.sha256(candidate.read_bytes()).hexdigest()==h:origin=candidate;break
  if hint.get('bundled'):origin=repo/hint['bundled']
  if origin:os.link(origin,p)
  else:p.write_bytes(b)
 assert p.read_bytes()==b
 record={'path':name,'sha256':h,'bytes':len(b),'mime':mime,'preload':preload,**hints.get(h,{}),**(extra or{})};records[h]=record;return'/'+name
def external(value,key=''):
 if isinstance(value,dict):return{k:external(v,k)for k,v in value.items()}
 if isinstance(value,list):return[external(v)for v in value]
 if isinstance(value,str)and value.startswith('data:')and';base64,'in value:
  header,text=value.split(';base64,',1);mime=header[5:];url=media(base64.b64decode(text),mime,not mime.startswith('image/'));return url if mime.startswith('image/')else'asset:'+mime+','+url
 return value
data=external(data);data['fontIndices']=media(base64.b64decode(original['fontIndices']),'application/octet-stream',True,{'htmlField':'fontIndices'})
# Use the already imported, calm front-facing cow. The UI-atlas palette is muted.
cow=spec['calmAnimals']['frames']['calm_cow_1']
icon={'src':'/assets/gratitude-farm/images/'+cow['sha256'][:24]+'.png','rect':[5,7,27,35],'outline':[[9,0],[10,3],[17,3],[20,4],[23,6],[25,9],[25,12],[27,14],[25,15],[25,25],[24,29],[21,32],[17,34],[9,34],[5,32],[2,30],[0,27],[0,19],[3,16],[6,14],[6,10],[8,9],[8,5],[7,4],[7,2]]}
app=repo/'assets/apps/gratitude-farm';app.mkdir(parents=True,exist_ok=True);data['caseyMedia']=[{k:r[k]for k in ['path','bytes']}for r in records.values()if r['preload']];(app/'data.json').write_text(json.dumps(data,separators=(',',':'))+'\n');(app/'icon.json').write_text(json.dumps(icon,indent=2)+'\n')
css=re.search(r'<style>(.*?)</style>',raw,re.S).group(1);(app/'farm.css').write_text(css.strip()+'\n')
markup=raw[:raw.index('<script>')];markup=re.sub(r'<meta http-equiv="Content-Security-Policy".*?>','<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src \'self\' data: blob:; media-src \'self\' blob:; style-src \'self\' \'unsafe-inline\'; script-src \'self\'; connect-src \'self\'; base-uri \'none\'">',markup);markup=re.sub(r'<style>.*?</style>','<link rel="stylesheet" href="farm.css">',markup,flags=re.S).replace('<body>','<body style="visibility:hidden">');(app/'Gratitude-Farm.html').write_text(markup+'<script src="farm.js" defer></script>\n</body></html>\n')
code=raw[raw.rfind('<script>')+8:raw.rfind('</script>')]
# Keep the title heart independent of actor/video readiness in older reviewed inputs.
for change in [c for name in ['gratitude-farm-title-heart-v1','gratitude-farm-water-v4','gratitude-farm-delete-days-v1','gratitude-farm-typing-v1','gratitude-farm-return-visits-v1','gratitude-farm-house-return-v2'] for c in json.loads((repo/'updates'/name/'patches.json').read_text())['changes']]:
 if change['after'] in code:continue
 assert code.count(change['before'])==1,'Unrecognized farm initialization'
 code=code.replace(change['before'],change['after'])
line=next(l for l in code.splitlines()if l.startswith('function decode64(s)'))
code=code.replace(line,"function decode64(s){const bytes=FARM_MEDIA.get(s);if(!bytes)throw Error('A local farm asset is unavailable.');return bytes.slice();}")
code=code.replace("if(e.target!==resize||!['ArrowLeft'","if(parent!==window)return;if(e.target!==resize||!['ArrowLeft'")
code=code.replace('indices=atob(DATA.fontIndices)','indices=decode64(DATA.fontIndices)').replace('const n=indices.charCodeAt(i)','const n=indices[i]')
prelude="""/* Reviewed standalone farm, with checksum-named local media and an isolated desktop bridge. */
(async()=>{
 const response=await fetch('data.json',{cache:'no-store'});if(!response.ok)throw Error('Farm configuration could not load.');const DATA=await response.json(),FARM_MEDIA=new Map();
 await Promise.all(DATA.caseyMedia.map(async r=>{const url='/'+r.path,reply=await fetch(url);if(!reply.ok)throw Error('A local farm asset could not load.');const bytes=new Uint8Array(await reply.arrayBuffer());if(bytes.length!==r.bytes)throw Error('A local farm asset is incomplete.');FARM_MEDIA.set(url,bytes);}));
"""
# The document URL supplies the base even though this code lives in an external script.
prelude=prelude.replace("fetch('data.json'", "fetch('/assets/apps/gratitude-farm/data.json'")
(app/'farm.js').write_text(prelude+code+'\n'+(root/'casey/bridge.js').read_text()+"\n})().catch(e=>{document.body.style.visibility='visible';document.querySelector('#help').textContent='Gratitude Farm could not load its local files. Run Add Gratitude Farm to Casey.cmd.';parent.postMessage({type:'casey-gratitude-farm',action:'error'},location.origin);console.error(e);});\n")
loader=repo/'assets/runtime/asset-loader.js';block=(root/'casey/loader.js').read_text()
if block not in loader.read_text():loader.write_text(loader.read_text()+'\n'+block)
ignore=repo/'.gitignore'
if '/assets/gratitude-farm/'not in ignore.read_text():ignore.write_text(ignore.read_text()+'\n# Original game media is imported locally for Gratitude Farm.\n/assets/gratitude-farm/\n')
manifest_path=repo/'assets/manifest.json';manifest=json.loads(manifest_path.read_text());mapping={r['path']:r for r in manifest['assets']}
code_files=['assets/apps/gratitude-farm-host.js','assets/apps/gratitude-farm-host.css']+[str(p.relative_to(repo))for p in app.iterdir()if p.is_file()]
code_records=[]
for name in code_files:
 p=repo/name;b=p.read_bytes();mime={'.js':'text/javascript','.css':'text/css','.html':'text/html','.json':'application/json'}[p.suffix];r={'path':name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'mime':mime};mapping[name]=r;code_records.append(r)
for r in records.values():mapping[r['path']]={k:r[k]for k in ['path','bytes','sha256','mime']}
manifest['assets']=list(mapping.values());manifest_path.write_text(json.dumps(manifest,indent=2)+'\n');install={'version':1,'files':code_records,'media':list(records.values()),'loaderSha256':hashlib.sha256(block.encode()).hexdigest(),'sourceSha256':hashlib.sha256(raw.encode()).hexdigest()};(root/'casey/install.json').write_text(json.dumps(install,indent=2)+'\n')
assert not re.search(r'data:(?:image|audio|video)/[^,]*;base64,',(app/'farm.js').read_text()+(app/'data.json').read_text());print({'codeBytes':sum(r['bytes']for r in code_records),'mediaFiles':len(records),'mediaBytes':sum(r['bytes']for r in records.values()),'standaloneAndOtherAppsPreserved':True})
