"""Pete and the dog keep animating, grounded, while the owner types a joy."""
from pathlib import Path
import json, shutil, time
from playwright.sync_api import sync_playwright

repo=Path(__file__).resolve().parents[2]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1000,'height':900})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:3000/',timeout=90000)
    page.wait_for_function('()=>window.FarmDay?.status().ready',timeout=100000)
    page.evaluate('OutdoorMockup.enterFarm()')
    page.wait_for_function("()=>FarmDay.status().stage==='joy'",timeout=12000)
    box=page.get_by_role('textbox',name="Today's joy",exact=True)
    box.fill('A quiet moment with the dog')
    pete=set();dog=set();pete_feet=set();dog_feet=set()
    begin=time.monotonic()
    while time.monotonic()-begin<10:
        state=page.evaluate("""()=>{
            const s=FarmActors.status(),d=s.animals.find(a=>a.id==='dog');
            const f=DATA.fieldIdle.peteFrames.find(f=>f.key===s.petePose);
            const foot=(key,anchor,y)=>{
                const im=IM[key],c=document.createElement('canvas');c.width=im.width;c.height=im.height;
                const q=c.getContext('2d');q.drawImage(im,0,0);const a=q.getImageData(0,0,c.width,c.height).data;
                let last=0;for(let row=0;row<c.height;row++)for(let col=0;col<c.width;col++)if(a[(row*c.width+col)*4+3]>=200)last=row;
                return y+last-anchor[1];
            };
            return{pete:s.petePose,dog:d.pose,p:[farmer.x,farmer.y],d:[d.x,d.y],
                peteFoot:f?foot(f.key,f.anchor_feet,farmer.y):null,
                dogFoot:foot(d.pose,DATA.calmAnimals.frames[d.pose].anchor,d.y),
                onGround:FarmGround.clear(farmer.x,farmer.y)&&FarmGround.clear(d.x,d.y,...FarmGround.footprint.dog)};
        }""")
        assert state['onGround'] and state['p']==[118,151],state
        pete.add(state['pete']);dog.add(state['dog'])
        pete_feet.add(state['peteFoot']);dog_feet.add(round(state['dogFoot'],3))
        assert box.input_value()=='A quiet moment with the dog'
        assert page.evaluate("document.activeElement===input && FarmDay.status().stage==='joy'")
        page.wait_for_timeout(45)
    assert pete=={f'field_pete_idle_{i}'for i in range(4)},pete
    assert {'calm_dog_3','calm_dog_65','calm_dog_66','calm_dog_67'}<=dog,dog
    assert pete_feet=={151} and max(dog_feet)-min(dog_feet)<=1,(pete_feet,dog_feet)
    page.evaluate("farmer.facing='NW'")
    page.wait_for_function("()=>farmer.facing==='SW' && FarmActors.status().petePose?.startsWith('field_pete_idle_')",timeout=3000)
    page.locator('#screen').screenshot(path='/workspace/gratitude-day-sequence/review/field-idle.png')
    assert not errors,errors
    browser.close()
report={'peteNativeIdlePoses':sorted(pete),'dogNativeIdlePoses':sorted(dog),'peteFootY':sorted(pete_feet),'dogFootY':sorted(dog_feet),'feetStayGrounded':True,'continuesWhileTextboxFocused':True,'typedJoyRetained':True,'noPageErrors':True}
(repo/'tools/gratitude-farm/FIELD-IDLE-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
