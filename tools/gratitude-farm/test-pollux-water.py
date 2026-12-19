"""Exercise the exact Pollux handoff and inspect the two animated water layers."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib,json,shutil
repo=Path(__file__).resolve().parents[2];cfg=json.loads((repo/'assets/apps/gratitude-farm/data.json').read_text())['springScene'];errors=[]
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1100,'height':900});pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto('http://127.0.0.1:3000/casey/',timeout=90000);pg.wait_for_function('!!window.CaseyGratitudeFarm');pg.locator('#caseyGratitudeFarmIcon').dblclick();prefix="document.querySelector('#caseyGratitudeFarm iframe').contentWindow."
 pg.wait_for_function(prefix+'FarmActors?.status().ready',timeout=90000);f=next(f for f in pg.frames if f.url.endswith('/Gratitude-Farm.html'))
 report=f.evaluate('''cfg=>{
 const screen=document.querySelector('#screen'),g=screen.getContext('2d'),original=g.drawImage,store=JSON.stringify({...localStorage}),specs=['pool','river'].map(kind=>{const poly=cfg[kind+'Polygon'];return{kind,x:Math.floor(Math.min(...poly.map(p=>p[0]))),y:Math.floor(Math.min(...poly.map(p=>p[1])))}}),samples={pool:[],river:[]};let source;
 const hash=p=>{let h=2166136261;for(let i=0;i<p.length;i++)h=Math.imul(h^p[i],16777619);return h>>>0;};
 g.drawImage=function(...args){const [canvas,x,y]=args;if(args.length===3&&canvas instanceof HTMLCanvasElement){if(x===0&&y===0&&canvas.width===384&&canvas.height===288)source=canvas.getContext('2d').getImageData(0,0,384,288).data;const spec=specs.find(s=>s.x===x&&s.y===y);if(spec){const pixels=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;let count=0;for(let py=0;py<canvas.height;py++)for(let px=0;px<canvas.width;px++){const i=(py*canvas.width+px)*4;if(!pixels[i+3])continue;if(pixels[i+3]!==255)throw Error('Water alpha changed');const o=((py+y)*384+px+x)*4;if(!(source[o+2]>source[o]+25&&source[o+2]>=source[o+1]-12))throw Error('Water painted a non-water pixel');count++;}samples[spec.kind].push({hash:hash(pixels),count});}}return original.apply(this,args);};
 try{FarmSpring.settle();for(let i=0;i<16;i++){FarmSpring.advance(.25);FarmSpring.draw();}}finally{g.drawImage=original;}
 const state=FarmWater.status(),saved=store===JSON.stringify({...localStorage});return{state,saved,animation:samples,settled:FarmSpring.status().settled,heartPixels:[...document.querySelector('.farm-titlebar canvas').getContext('2d').getImageData(0,0,20,20).data].filter((v,i)=>i%4===3&&v>128).length};
 }''',cfg)
 assert report['state']['version']==4 and report['state']['frames']>=16 and report['saved'] and report['settled'] and report['heartPixels']>100,report
 for kind in ['pool','river']:
  samples=report['animation'][kind];assert len(samples)==16 and len(set(s['hash']for s in samples))>10 and all(s['count']>100 for s in samples),report
  report['animation'][kind]={'framesSampled':len(samples),'distinctLayers':len(set(s['hash']for s in samples)),'minAnimatedPixels':min(s['count']for s in samples),'maxAnimatedPixels':max(s['count']for s in samples)}
 assert not errors,errors;b.close()
report['workingFarmSha256']=hashlib.sha256((repo/'assets/apps/gratitude-farm/farm.js').read_bytes()).hexdigest();report['onlyWaterColoredPixelsRepainted']=True;report['solidPixelColors']=True;report['noPageErrors']=True
(repo/'tools/gratitude-farm/POLLUX-WATER-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
