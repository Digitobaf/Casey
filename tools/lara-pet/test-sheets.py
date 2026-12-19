from playwright.sync_api import sync_playwright
from pathlib import Path
import shutil,json,subprocess,argparse,atexit
repo=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser();parser.add_argument('--report-dir',type=Path,required=True);args=parser.parse_args();out=args.report_dir.resolve();out.mkdir(parents=True,exist_ok=True)
server=subprocess.Popen(['node',str(repo/'tools/simpom-casey/test-server.mjs'),str(repo)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);port=server.stdout.readline().strip();assert port
atexit.register(lambda:(server.terminate(),server.wait()))
url='http://127.0.0.1:'+port
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);page=b.new_page(viewport={'width':1450,'height':1050});errors=[];failed=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('response',lambda r:failed.append(r.url)if r.status>=400 and'/lara' in r.url else None);page.goto(url);page.wait_for_function('!!window.CaseyLara');page.locator('#caseyLaraIcon').dblclick();page.wait_for_function('document.querySelector("#caseyLara").dataset.move==="idle"');page.wait_for_timeout(200);print(page.evaluate('CaseyLara.status()'));page.screenshot(path=str(out/'first.png'));print('errors',errors,'failed',failed)
 # Check decoding of every original sheet at its native size without storing them all.
 data=page.evaluate('''async()=>{const m=await(await fetch('/assets/apps/lara-manifest.json')).json(),out=[];for(const[name,move]of Object.entries(m.moves))for(const[view,v]of Object.entries(move.views)){const image=new Image();image.src=v.sheet;try{await image.decode();const c=document.createElement('canvas');c.width=v.frame_w;c.height=v.frame_h;const g=c.getContext('2d');g.drawImage(image,0,0,v.frame_w,v.frame_h,0,0,v.frame_w,v.frame_h);const a=g.getImageData(0,0,c.width,c.height).data;out.push({name,view,width:image.naturalWidth,ok:a.some((x,i)=>i%4===3&&x>0)});}catch(e){out.push({name,view,error:e.message});}image.src='';}return out;}''');Path(str(out/'sheet-decode.json')).write_text(json.dumps(data,indent=2));print('Sheets:',len(data),'failures:',[d for d in data if not d.get('ok')]);assert all(d.get('ok')for d in data);assert not errors and not failed;(out/'runtime.json').write_text(json.dumps(dict(errors=errors,failed=failed,views=len(data)),indent=2));b.close()
