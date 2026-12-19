import sys,json,time
from pathlib import Path

from app_support import configure
from playwright.sync_api import sync_playwright
app,out,url,chromium=configure()
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=chromium,args=['--no-sandbox']);page=b.new_page(viewport={'width':1100,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 saved={'focus':42,'break':17,'long':38,'every':3,'done':1,'volume':.4,'remaining':2520000,'mode':'focus','objectId':'98e0f8bd','catalogOpen':False}
 page.add_init_script('if(!sessionStorage.seeded){sessionStorage.seeded=1;localStorage.setItem("sims-pomodoro-mockup:v3",'+json.dumps(json.dumps(saved))+');}');page.goto(url+'/SimPom.html');page.wait_for_function('!document.querySelector("[data-action=start]").disabled');assert page.locator('.sp-clock').inner_text()=='42:00'
 root=page.locator('#sims-pomodoro-preview').bounding_box();assert root['width']==300 and root['height']<530
 scale=page.locator('.sp-canvas').get_attribute('data-scale');view=page.locator('.sp-canvas').get_attribute('data-view')
 page.click('[data-action=volume-up]');assert page.evaluate('JSON.parse(localStorage.getItem("sims-pomodoro-mockup:v3")).volume')==.5;assert page.locator('.sp-canvas').get_attribute('data-scale')==scale
 page.click('[data-action=volume-down]');assert page.evaluate('JSON.parse(localStorage.getItem("sims-pomodoro-mockup:v3")).volume')==.4
 page.click('[data-action=view-right]');assert page.locator('.sp-canvas').get_attribute('data-view')!=view
 page.click('.sp-build');assert page.locator('#sims-pomodoro-preview').get_attribute('data-mode')=='build';neutral=page.locator('.sp-buy-art').evaluate('e=>getComputedStyle(e).backgroundPosition');panel=page.locator('.sp-panel').bounding_box();dock=page.locator('.sp-settings').bounding_box();assert panel['x']<dock['x']<panel['x']+panel['width'];assert abs(dock['y']+dock['height']-panel['y']-panel['height']+300/220)<.05;assert abs(dock['height']-100*300/220)<.05
 for mode,n in [('focus',37),('break',19),('long',46)]:page.locator('[data-duration='+mode+']').fill(str(n));page.locator('[data-duration='+mode+']').press('Tab')
 page.locator('.sp-cycles').fill('5');page.locator('.sp-cycles').press('Tab');page.locator('.sp-music-enabled').uncheck();page.locator('.sp-build-footer [data-action=settings]').click();assert not page.locator('.sp-settings').is_visible();assert page.locator('.sp-clock').inner_text()=='37:00'
 page.click('.sp-buy');assert page.locator('.sp-buy-art').evaluate('e=>getComputedStyle(e).backgroundPosition')!=neutral;assert page.locator('.sp-tile').count()==16;assert not page.locator('.sp-settings').is_visible();box=page.locator('.sp-catalog').bounding_box();assert panel['x']<box['x']<panel['x']+panel['width'];assert abs(box['height']-dock['height'])<.02;assert abs(box['y']-dock['y'])<.02
 page.locator('.sp-tile').first.hover();assert page.locator('.sp-object-preview').is_visible();preview=page.locator('.sp-object-preview').bounding_box();assert preview['y']+preview['height']<=box['y']+1;page.keyboard.press('Escape')
 page.click('.sp-live-mode');assert not page.locator('.sp-catalog').is_visible();page.wait_for_timeout(1200);assert page.locator('.sp-clock').inner_text()!='37:00';page.click('[data-action=pause]');page.click('.sp-transport-play');assert page.locator('[data-action=pause]').is_enabled();page.click('[data-action=pause]');clock=page.locator('.sp-clock').inner_text();page.click('.sp-buy');page.click('.sp-build');assert page.locator('.sp-clock').inner_text()==clock
 page.reload();page.wait_for_function('!document.querySelector("[data-action=start]").disabled');assert page.locator('[data-duration=focus]').input_value()=='37';assert page.locator('[data-duration=break]').input_value()=='19';assert page.locator('[data-duration=long]').input_value()=='46';assert page.locator('.sp-cycles').input_value()=='5';assert not page.locator('.sp-music-enabled').is_checked();assert not errors,errors
 report={'noPageErrors':True,'savedSettingsRetained':True,'volumeDoesNotScaleSprites':True,'arrowsRotate':True,'equalDockHeights':100*300/220,'rightDocksMatchVisibleShellBase':True,'buyHighlightOnlyInBuy':True,'sixteenTilesAndHoverAbove':True,'editableDurationsPersist':True,'musicTogglePersists':True,'liveStartsAndPauseWorks':True,'closedFootprint':root}
 (out/'compact-checks.json').write_text(json.dumps(report,indent=2));print(json.dumps(report));b.close()
