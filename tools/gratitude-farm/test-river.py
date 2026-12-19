"""Verify the river stays still without changing its banks or diary data."""
from pathlib import Path
import base64
import json
import shutil
from playwright.sync_api import sync_playwright

repo = Path(__file__).resolve().parents[2]
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:3000/', timeout=90000)
    page.wait_for_function('() => window.FarmDay?.status().ready', timeout=100000)
    result = page.evaluate("""() => {
        const storage = JSON.stringify({...localStorage});
        FarmSpring.settle();
        FarmSpring.draw();
        const first = g.getImageData(0,0,W,H).data.slice();
        FarmSpring.advance(.8);
        FarmSpring.draw();
        const second = g.getImageData(0,0,W,H).data;
        const poly = DATA.springScene.riverPolygon;
        const inside = (x,y) => {
            let hit=false;
            for(let i=0,j=poly.length-1;i<poly.length;j=i++){
                const a=poly[i],b=poly[j];
                if((a[1]>y)!==(b[1]>y) && x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]) hit=!hit;
            }
            return hit;
        };
        let waterChanged=0,bankChanged=0,bankSamples=0;
        for(let y=2;y<56;y++)for(let x=245;x<380;x++){
            const i=(y*W+x)*4;
            const delta=Math.abs(first[i]-second[i])+Math.abs(first[i+1]-second[i+1])+Math.abs(first[i+2]-second[i+2]);
            if(inside(x,y)){if(delta>8)waterChanged++;}
            else if([-2,0,2].every(dx=>[-2,0,2].every(dy=>!inside(x+dx,y+dy)))){
                bankSamples++;if(delta>0)bankChanged++;
            }
        }
        return {waterChanged,bankChanged,bankSamples,storageUnchanged:storage===JSON.stringify({...localStorage}),image:canvas.toDataURL()};
    }""")
    assert result['waterChanged'] == 0, result['waterChanged']
    assert result['bankSamples'] > 1000 and result['bankChanged'] == 0, result
    assert result['storageUnchanged'] and not errors, errors
    Path('/workspace/gratitude-day-sequence/review/river-flow.png').write_bytes(base64.b64decode(result.pop('image').split(',', 1)[1]))
    browser.close()
result['noPageErrors'] = True
result['waterAnimationRemoved'] = True
(repo/'tools/gratitude-farm/RIVER-VERIFICATION.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result))
