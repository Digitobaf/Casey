"""Import the owner's original hen PNGs and reference locally; publish code only."""
from pathlib import Path
import argparse,hashlib,json,zipfile,base64
here=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def build(sprites,reference,out):
 spec=json.loads((here/'sources.json').read_text());data={**spec,'images':{}}
 with zipfile.ZipFile(sprites)as z:
  for key,r in spec['frames'].items():
   b=z.read(r['path'])
   if len(b)!=r['bytes']or sha(b)!=r['sha256']:raise ValueError('Original sprite differs: '+r['path'])
   data['images'][key]='data:image/png;base64,'+base64.b64encode(b).decode()
 b=Path(reference).read_bytes();r=spec['reference']
 if len(b)!=r['bytes']or sha(b)!=r['sha256']:raise ValueError('The original reference video differs.')
 data['referenceVideo']='data:video/mp4;base64,'+base64.b64encode(b).decode()
 template=(here/'template.html').read_text();html=template.replace('__DATA__',json.dumps(data,separators=(',',':'))).replace('__APP__',(here/'app.js').read_text())
 out=Path(out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(html);return {'output':str(out),'bytes':out.stat().st_size,'sha256':sha(out.read_bytes())}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--sprites',required=True);p.add_argument('--reference',required=True);p.add_argument('--out',required=True);a=p.parse_args();print(json.dumps(build(a.sprites,a.reference,a.out)))
