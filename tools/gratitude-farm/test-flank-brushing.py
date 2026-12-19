"""Check actual brush contact on the body, away from the muzzle."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil,time,json
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);page=b.new_page(viewport={'width':1000,'height':900});errors=[];samples=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://127.0.0.1:3000/',timeout=90000)
 def wait(expr,seconds=40):
  end=time.monotonic()+seconds
  while not page.evaluate(expr):
   assert time.monotonic()<end,(expr,errors,page.evaluate('window.FarmDay?.status()'));page.wait_for_timeout(25)
 wait('window.FarmDay?.status().ready',100);page.evaluate('OutdoorMockup.enterFarm()');wait("FarmDay.status().stage==='joy'",10)
 for i,name in enumerate(['cow','sheep']):
  box=page.get_by_role('textbox',name="Today's joy",exact=True);box.fill('A small joy '+str(i+1));box.press('Enter');wait("OutdoorMockup.status().care?.animal==='"+name+"'&&OutdoorMockup.status().care.frame===2",25);page.locator('#screen').screenshot(path='/workspace/gratitude-day-sequence/review/brush-'+name+'-side.png')
  sample=page.evaluate("""(id)=>{const a=animals.find(a=>a.id===id),state=FarmActors.status().animals.find(a=>a.id===id),f=DATA.brush[2],x=farmer.x+(farmer.flip?14:-14),y=farmer.y-24,meta=DATA.animalMotion.poses[a.key],lx=Math.round(meta.anchor[0]+(a.flip?-(x-a.x):x-a.x)),ly=Math.round(meta.anchor[1]+y-a.y),c=document.createElement('canvas');c.width=IM[a.key].width;c.height=IM[a.key].height;const q=c.getContext('2d');q.drawImage(IM[a.key],0,0);return {id,animal:{x:a.x,y:a.y,flip:a.flip},farmer:{x:farmer.x,y:farmer.y,flip:farmer.flip},brush:{x,y},contactAlpha:q.getImageData(lx,ly,1,1).data[3],side:state.brushingSide};}""",name);side=-1 if sample['animal']['flip']else 1;head=sample['animal']['x']-side*(20 if name=='cow'else 15);assert sample['contactAlpha']>200 and abs(sample['brush']['x']-head)>12 and side*(sample['brush']['x']-sample['animal']['x'])>-5,sample;samples.append(sample);print(sample,flush=True)
  wait("FarmDay.status().joyIndex==="+str(i+1)+"&&FarmDay.status().stage==='joy'",10)
 assert not errors,errors;b.close()
 (Path(__file__).resolve().parents[2]/'tools/gratitude-farm/FLANK-BRUSHING-VERIFICATION.json').write_text(json.dumps({'contactSamples':samples,'brushTouchesOpaqueBodyAwayFromMuzzle':True,'noPageErrors':True},indent=2)+'\n')
