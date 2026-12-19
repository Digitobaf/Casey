"""Verify complete glossy red hearts and centered dates/times in the browser's zone."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil

repo=Path(__file__).resolve().parents[2]
cases=[('Asia/Manila','12 Sat','AM 2:07'),('America/Los_Angeles','11 Fri','AM 10:07')]
clocks=[]
with sync_playwright()as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    for zone,day,clock in cases:
        context=browser.new_context(timezone_id=zone,viewport={'width':1000,'height':900})
        page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.add_init_script("""(()=>{const NativeDate=Date;window.testClockTime=NativeDate.parse('2026-12-11T18:07:00Z');window.Date=class extends NativeDate{constructor(...args){super(...(args.length?args:[window.testClockTime]));}static now(){return window.testClockTime;}};})()""")
        page.goto('http://127.0.0.1:3000/',timeout=90000)
        page.wait_for_function('()=>window.FarmDay?.status().ready&&IM.heartGlyph',timeout=100000)
        page.evaluate("""()=>{OutdoorMockup.enterFarm();window.hudCalls=[];const native=text;text=(s,x,y)=>{if(y===10||y===24)hudCalls.push({s,x,y});return native(s,x,y);};}""")
        page.wait_for_timeout(100)
        calls=page.evaluate('hudCalls.slice(-2)')
        assert [c['s']for c in calls]==[day,clock],(zone,calls)
        assert all(c['x']+len(c['s'])*4==336 for c in calls),calls
        page.evaluate('window.testClockTime+=60000');page.wait_for_timeout(100)
        assert page.evaluate('hudCalls.at(-1).s')==clock[:-2]+'08'
        clocks.append({'zone':zone,'day':day,'clock':clock,'centerX':336})
        if zone=='Asia/Manila':
            heart=page.evaluate("""()=>{
                const glyph=IM.heartGlyph,large=IM.heart,icon=document.querySelector('.farm-titlebar .farm-app-icon');
                const b=large.getContext('2d').getImageData(0,0,large.width,large.height).data;
                const c=icon.getContext('2d').getImageData(0,0,icon.width,icon.height).data;
                const border=(p,w,h)=>{let n=0;for(let y=0;y<h;y++)for(let x=0;x<w;x++)if((x===0||y===0||x===w-1||y===h-1)&&p[(y*w+x)*4+3])n++;return n;};
                const inspect=(p,w,h)=>{let red=0,shine=0,tip=0,left=0,right=0;for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*w+x)*4;if(p[i+3]<128)continue;if(p[i]>120&&p[i]>p[i+1]*1.5&&p[i]>p[i+2]*1.5)red++;if(p[i]>200&&p[i+1]>130&&p[i+2]>130&&x<w/2&&y<h/2)shine++;if(y>=h*.7)tip++;if(y<h/2){if(x<w/2)left++;else right++;}}return{red,shine,tip,leftLobe:left,rightLobe:right,border:border(p,w,h)};};
                return{glyph:[glyph.width,glyph.height],reaction:[large.width,large.height],icon:[icon.width,icon.height],reactionPixels:inspect(b,large.width,large.height),iconPixels:inspect(c,icon.width,icon.height)};
            }""")
            assert heart['reaction']==[22,20] and heart['icon']==[20,20],heart
            for target in ['reactionPixels','iconPixels']:
                px=heart[target]
                assert px['red']>55 and px['shine']>0 and px['tip']>0 and px['leftLobe']>10 and px['rightLobe']>10,heart
                assert px['border']==0,heart
            page.wait_for_function("()=>FarmDay.status().stage==='joy'",timeout=10000)
            page.evaluate("reaction={animal:animals.find(a=>a.id==='sheep'),at:performance.now()};drawFarm(performance.now())")
            page.locator('#screen').screenshot(path='/workspace/gratitude-day-sequence/review/clear-animal-heart.png')
            page.locator('.farm-titlebar').screenshot(path='/workspace/gratitude-day-sequence/review/clear-title-heart.png')
        assert not errors,errors
        context.close()
    browser.close()
report={'localClockCases':clocks,'updatesAtMinuteChange':True,'hudLinesCentered':True,'glossyRedHeart':heart,'noPageErrors':True}
(repo/'tools/gratitude-farm/HEART-CLOCK-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
