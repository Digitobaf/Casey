"""Compare the live shortcut with Casey's desktop and exercise native selection/launch."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
repo=Path(__file__).resolve().parents[2]
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 pg=b.new_page(viewport={'width':1450,'height':1050});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto('http://127.0.0.1:3000/casey/',timeout=90000);pg.wait_for_function('!!window.CaseyGratitudeFarm')
 icon=pg.locator('#caseyGratitudeFarmIcon');native=pg.locator('#icons .icon').filter(has_text='Dog-Eared')
 def styles(el):return el.evaluate('''n=>{const s=getComputedStyle(n),l=getComputedStyle(n.querySelector('span'));return {background:s.backgroundColor,border:s.borderWidth,shadow:s.boxShadow,font:s.font,width:s.width,height:s.height,padding:s.padding,labelColor:l.color,labelBackground:l.backgroundColor,labelShadow:l.textShadow}}''')
 assert styles(icon)==styles(native),(styles(icon),styles(native))
 assert not pg.evaluate('CaseyGratitudeFarm.status().frameCreated')
 pg.wait_for_function("(()=>{const c=document.querySelector('#caseyGratitudeFarmIcon canvas');return c.getContext('2d').getImageData(0,0,32,32).data.some((v,i)=>i%4===3&&v>0)})()")
 pixels=icon.locator('canvas').evaluate('''c=>{const p=c.getContext('2d').getImageData(0,0,32,32).data;let dark=0,tan=0,opaque=0,edge=0;for(let y=0;y<32;y++)for(let x=0;x<32;x++){let i=(y*32+x)*4;if(p[i+3]<128)continue;opaque++;if(p[i]<70&&p[i+1]<70&&p[i+2]<70)dark++;if(p[i]>p[i+1]+15&&p[i+1]>p[i+2]+15)tan++;if(x===0||x===31||y===0||y===31)edge++;}return{dark,tan,opaque,edge}}''')
 assert pixels['dark']>20 and pixels['tan']>40 and 250<pixels['opaque']<700 and pixels['edge']==0,pixels
 # Native selection and clearing, with no browser text selection or button rectangle.
 native.click();selected=styles(native);icon.click();assert styles(icon)==selected
 assert pg.evaluate('getSelection().toString()')==''
 pg.mouse.click(900,800);assert not icon.evaluate("n=>n.classList.contains('sel')")
 assert styles(icon)['background']=='rgba(0, 0, 0, 0)'
 # Native desktop drag still snaps and persists this same shortcut.
 before=icon.bounding_box();pg.mouse.move(before['x']+40,before['y']+20);pg.mouse.down();pg.mouse.move(before['x']+128,before['y']+20,steps=8);pg.mouse.up()
 after=icon.bounding_box();assert abs(after['x']-before['x']-88)<2,(before,after)
 assert pg.evaluate("JSON.parse(localStorage.getItem('caseysRoom:desktopIcons:v3')).caseyGratitudeFarmIcon")
 # Keyboard and double-click retain the existing lazy window, without duplicate frames.
 icon.focus();pg.keyboard.press('Enter');pg.wait_for_function('CaseyGratitudeFarm.status().ready',timeout=90000)
 pg.evaluate('CaseyGratitudeFarm.close()');pg.wait_for_timeout(400);icon.dblclick();assert pg.evaluate("CaseyGratitudeFarm.status().mode==='open'&&document.querySelectorAll('#caseyGratitudeFarm iframe').length===1")
 pg.evaluate('CaseyGratitudeFarm.close()');pg.mouse.click(900,800)
 # The same styles survive a scaled Casey desktop.
 pg.evaluate("document.querySelector('#screen').style.transform='scale(.72)'")
 assert styles(icon)==styles(native)
 assert not errors,errors
 b.close()
report={'desktopStyleMatchesNativeShortcut':True,'transparentButtonAndUnselectedLabel':True,'nativeCowColorsAndUnclippedAlpha':pixels,'nativeSelectionClearsWithoutTextSelection':True,'desktopDragAndPositionPersistence':True,'keyboardAndDoubleClickLaunchSameFrame':True,'scaledDesktopStyleMatches':True,'noPageErrors':True}
(repo/'tools/gratitude-farm/CASEY-ICON-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
