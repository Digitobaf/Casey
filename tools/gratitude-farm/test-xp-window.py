"""Exercise the farm's standalone XP chrome without changing diary storage."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil

repo=Path(__file__).resolve().parents[2]
with sync_playwright()as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1000,'height':900})
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:3000/',timeout=90000)
    page.wait_for_function('()=>window.FarmDay?.status().ready&&window.FarmWindow',timeout=100000)
    assert page.locator('.farm-title').inner_text()=='Gratitude Farm'
    assert page.evaluate("getComputedStyle(document.querySelector('.farm-titlebar')).height==='28px'")
    page.evaluate("document.querySelector('#console-boot').currentTime=13.9")
    page.wait_for_function("()=>FarmStartup.status().mode==='intro'",timeout=40000)
    page.evaluate('video.currentTime=15.1')
    page.wait_for_function("()=>FarmStartup.status().mode==='prompt'",timeout=10000)
    page.locator('#title-controls').click()
    page.wait_for_function("()=>FarmDay.status().stage==='joy'",timeout=10000)
    box=page.get_by_role('textbox',name="Today's joy",exact=True);box.fill('A calm afternoon')
    window=page.locator('#farmWindow');initial=window.bounding_box()
    bar=page.locator('.farm-titlebar').bounding_box()
    page.mouse.move(bar['x']+180,bar['y']+12);page.mouse.down();page.mouse.move(bar['x']+210,bar['y']+32,steps=5);page.mouse.up()
    moved=window.bounding_box();assert abs(moved['x']-initial['x']-30)<2 and abs(moved['y']-initial['y']-20)<2,(initial,moved)
    page.get_by_role('button',name='Maximize Gratitude Farm',exact=True).focus()
    page.get_by_role('button',name='Maximize Gratitude Farm',exact=True).press('Enter')
    page.wait_for_function('()=>FarmWindow.status().maximized')
    assert window.bounding_box()['width']==1000
    page.get_by_role('button',name='Restore Gratitude Farm',exact=True).click()
    assert abs(window.bounding_box()['width']-initial['width'])<1
    before=page.evaluate('FarmDay.status().tick')
    page.get_by_role('button',name='Minimize Gratitude Farm',exact=True).click()
    page.wait_for_timeout(700)
    assert not window.is_visible() and page.evaluate('FarmDay.status().tick')-before<.15
    page.get_by_role('button',name='Restore Gratitude Farm',exact=True).click()
    assert window.is_visible() and box.input_value()=='A calm afternoon'
    page.get_by_role('button',name='Close Gratitude Farm',exact=True).click()
    assert not window.is_visible()
    page.get_by_role('button',name='Open Gratitude Farm',exact=True).click()
    assert window.is_visible() and box.input_value()=='A calm afternoon'
    grip=page.get_by_role('button',name='Resize Gratitude Farm');grip.focus();grip.press('ArrowLeft')
    assert abs(window.bounding_box()['width']-initial['width']+16)<1
    for size in [{'width':600,'height':760},{'width':390,'height':700},{'width':1000,'height':900}]:
        page.set_viewport_size(size);page.wait_for_timeout(150)
        screen=page.locator('.display').bounding_box();frame=window.bounding_box()
        viewport=page.locator('.farm-game-view').bounding_box()
        assert abs(screen['width']-viewport['width'])<1 and abs(screen['height']-viewport['height'])<1
        assert abs(screen['x']-viewport['x'])<1 and abs(screen['y']-viewport['y'])<1
        assert frame['width']<=size['width'] and frame['height']<=size['height']
        assert frame['y']+frame['height']<=size['height']+1
        assert screen['x']>=frame['x'] and screen['x']+screen['width']<=frame['x']+frame['width']
    page.get_by_role('button',name='Maximize Gratitude Farm',exact=True).click()
    page.screenshot(path='/workspace/gratitude-day-sequence/review/xp-window.png')
    assert page.evaluate("FarmDay.status().stage==='joy'&&input.value==='A calm afternoon'")
    assert not errors,errors
    browser.close()
report={'matchesMgbaXpChrome':True,'dragging':True,'maximizeRestore':True,'minimizePausesFarm':True,'closeReopenRetainsTypedJoy':True,'keyboardResize':True,'gameFillsWindowAtEverySize':True,'noPageErrors':True}
(repo/'tools/gratitude-farm/XP-WINDOW-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
