"""Verify the supplied booth, physical controls and floating request slip."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib, json, shutil
root=Path(__file__).resolve().parent
booth=root/'assets/art/booth-original/tamp (4).png'
expected_hash=hashlib.sha256(booth.read_bytes()).hexdigest()
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    context=browser.new_context(viewport={'width':900,'height':1100},reduced_motion='reduce')
    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:3000/The-Penny-Library.html');page.wait_for_selector('.library[data-ready="true"]')
    page.wait_for_function('()=>document.querySelector(".window").dataset.timeOfDay')
    saved=page.evaluate('PennyLibrary.getState()');saved['sound']=False;saved['dailyRenewal']={'done':True,'card':'','requestIndex':-1}
    for patron in saved['deck']:patron.update(title='The House on Briar Lane',card='001427')
    page.evaluate('(s)=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',saved);page.reload();page.wait_for_selector('.library[data-ready="true"]')
    assert page.locator('.booth-image').first.evaluate('n=>n.complete&&n.naturalWidth===1192&&n.naturalHeight===1320')
    page.locator('#bell').click();page.wait_for_function('()=>document.querySelector("#slip-popup").open')
    assert page.locator('#slip-popup').evaluate('n=>n.open&&!n.matches(":modal")')
    stage=page.locator('.booth-stage').bounding_box()
    assert abs(stage['width']/stage['height']-1192/1320)<.001
    def in_window(x,y):
        return page.evaluate('p=>Boolean(document.elementFromPoint(p.x,p.y)?.closest(".window"))',{'x':stage['x']+x*stage['width']/1192,'y':stage['y']+y*stage['height']/1320})
    page.locator('#close-slip').click()
    assert in_window(600,500) and in_window(400,240)
    assert not in_window(300,600) and not in_window(760,720) and not in_window(240,250)
    page.locator('#bell').click();page.wait_for_function('()=>document.querySelector("#slip-popup").open');assert page.locator('#slip-popup').evaluate('n=>n.open')
    before=page.locator('#slip-popup').bounding_box();handle=page.locator('#slip-popup').bounding_box()
    page.mouse.move(handle['x']+70,handle['y']+10);page.mouse.down();page.mouse.move(handle['x']-70,handle['y']+65,steps=6);page.mouse.up()
    after=page.locator('#slip-popup').bounding_box();assert abs(after['x']-before['x'])>60
    page.keyboard.press('Escape');assert not page.locator('#slip-popup').evaluate('n=>n.open')
    page.locator('#read-slip').click();assert page.locator('#slip-popup').evaluate('n=>n.open')
    # An open floating slip does not block typing into the pictured terminal.
    patron=page.evaluate('PennyLibrary.getState().deck[0]')
    page.locator('#title-input').fill(patron['title']);page.locator('#title-input').press('Enter')
    assert page.locator('#card-form').is_visible() and not page.locator('#title-form').is_visible()
    assert 'BOOK:' in page.locator('#terminal-history').inner_text()
    page.locator('#card-input').fill(patron['card']);page.locator('#card-input').press('Enter')
    assert 'CARD: VALID' in page.locator('#terminal-history').inner_text()
    page.locator('#decision-input').fill('APPROVED');assert page.locator('#stamp').is_enabled()
    page.locator('#stamp').click()
    page.wait_for_function('()=>PennyLibrary.getState().index===1 && PennyLibrary.getState().stage!=="served"')
    assert page.evaluate('PennyLibrary.totals().pennies')==1
    assert not page.locator('#slip-popup').evaluate('n=>n.open')
    page.locator('#bell').click();page.wait_for_function('()=>document.querySelector("#slip-popup").open')
    # Popup stays reachable when the browser becomes narrow.
    page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(100)
    r=page.locator('#slip-popup').bounding_box()
    assert r['x']>=0 and r['x']+r['width']<=390 and r['y']>=0 and r['y']+r['height']<=844
    page.locator('#close-slip').click();page.locator('#monitor-open').click()
    assert page.locator('.terminal').evaluate('n=>n.classList.contains("is-expanded")')
    assert not page.locator('#slip-popup').evaluate('n=>n.open')
    patron=page.evaluate('PennyLibrary.getState().deck[1]')
    page.locator('#title-input').fill(patron['title']);page.locator('#title-input').press('Enter')
    page.locator('#card-input').fill(patron['card']);page.locator('#card-input').press('Enter')
    page.locator('#decision-input').fill('DENIED')
    assert page.locator('#stamp').is_disabled()
    page.locator('#decision-input').press('Enter')
    page.wait_for_function('()=>PennyLibrary.getState().index===2 && PennyLibrary.getState().stage!=="served"')
    assert page.evaluate('PennyLibrary.totals().pennies')==1
    page.locator('#bell').click();page.wait_for_function('()=>document.querySelector("#slip-popup").open')
    # Approval still returns to the physical stamp without another Enter.
    page.locator('#close-slip').click();page.locator('#monitor-open').click()
    patron=page.evaluate('PennyLibrary.getState().deck[2]')
    page.locator('#title-input').fill(patron['title']);page.locator('#title-input').press('Enter')
    page.locator('#card-input').fill(patron['card']);page.locator('#card-input').press('Enter')
    page.locator('#decision-input').fill('APPROVED')
    assert not page.locator('.terminal').evaluate('n=>n.classList.contains("is-expanded")')
    page.locator('#stamp').click()
    page.wait_for_function('()=>PennyLibrary.getState().index===3 && PennyLibrary.getState().stage!=="served"')
    assert page.evaluate('PennyLibrary.totals().pennies')==2
    page.locator('#bell').click();page.wait_for_function('()=>document.querySelector("#slip-popup").open')
    for width,height in [(320,740),(640,360),(1200,900)]:
        page.set_viewport_size({'width':width,'height':height});page.wait_for_timeout(60)
        r=page.locator('#slip-popup').bounding_box()
        assert r['x']>=0 and r['x']+r['width']<=width+1 and r['y']>=0 and r['y']+r['height']<=height+1
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.set_viewport_size({'width':900,'height':1100});page.locator('#close-slip').click()
    page.screenshot(path=str(root/'review/booth-current.png'),full_page=True)
    page.locator('#read-slip').click();page.screenshot(path=str(root/'review/booth-popup-current.png'),full_page=True)
    assert not errors,errors
    context.close();browser.close()
assert hashlib.sha256(booth.read_bytes()).hexdigest()==expected_hash
report={'boothSha256':expected_hash,'original1192x1320ImageUntouched':True,'originalAspectRatio':True,'windowClipPreservesForegroundMonitorAndBell':True,'floatingSlipIsNonModalAndDraggable':True,'slipCloseEscapeAndReopenBell':True,'typingWorksWithSlipOpen':True,'physicalBrassStampWorks':True,'smallScreenTerminalExpansion':True,'mobileApprovalReturnsToPhysicalStampWithoutExtraEnter':True,'mobileDenialUsesEnterWithoutStamp':True,'popupStaysInViewportAfterResize':True,'noHorizontalOverflow':True,'pageErrors':errors}
(root/'review/booth-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
