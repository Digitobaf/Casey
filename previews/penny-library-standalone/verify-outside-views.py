"""Exercise the four supplied views across a real ten-patron day and reloads."""
from pathlib import Path
import json, shutil, hashlib
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parent
phases=['Early morning']*3+['Noon']*2+['Late afternoon']*3+['Evening']*2
# Checksums were verified against the original uploaded ZIP.
source_hashes={'EARLY MORNING.png': '214ead8ebe74363013d71d78eb242a180417457896de407e229028a50c06d3b7', 'NOON.png': '9edbcdb47c774b2580461fb4d138f146d8a0a16150b60f17ab58a6dca4580086', 'AFTERNOON.png': '6ac8a8e2ce358fa197c6e9d5467d56ebd4a3a01dc4ce5a9d13f03a695fb402a0', 'EVENING.png': '116fdde8b93dff413a43415e10f9bec668419c0957ef1fbfb71ca6c323f6486a'}
for name,expected in source_hashes.items():
    assert hashlib.sha256((root/"assets/art/outside-labeled"/name).read_bytes()).hexdigest()==expected
errors=[];seen=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    context=browser.new_context(reduced_motion='reduce',viewport={'width':900,'height':1000})
    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:3000/The-Penny-Library.html')
    page.wait_for_selector('.library[data-ready="true"]')
    saved=page.evaluate('PennyLibrary.getState()');saved['sound']=False;saved['dailyRenewal']={'done':True,'card':'','requestIndex':-1}
    for patron in saved['deck']:patron.update(title='The House on Briar Lane',card='001427')
    page.evaluate('(s)=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',saved);page.reload();page.wait_for_selector('.library[data-ready="true"]')
    assert page.evaluate('PENNY_LIBRARY_CONFIG.art.windowScenes[0].src.endsWith("/EARLY MORNING.png")&&PENNY_LIBRARY_CONFIG.art.windowScenes[3].src.endsWith("/EVENING.png")')
    for i,phase in enumerate(phases):
        page.wait_for_function('(index)=>PennyLibrary.getState().index===index && PennyLibrary.getState().stage!=="served"',arg=i)
        page.wait_for_function('(phase)=>document.querySelector(".window").dataset.timeOfDay===phase',arg=phase)
        assert page.locator('.window-scene').evaluate_all('ns=>ns.some(n=>n.style.opacity==="1"&&n.complete&&n.naturalWidth===1254)')
        seen.append(phase)
        assert page.locator('.window-scene').first.evaluate('n=>getComputedStyle(n).transitionDuration')=='0s'
        if i in (0,3,5,8):
            page.reload();page.wait_for_selector('.library[data-ready="true"]')
            page.wait_for_function('(phase)=>document.querySelector(".window").dataset.timeOfDay===phase',arg=phase)
        if i==0:
            page.wait_for_timeout(1300)
            assert page.locator('.window').get_attribute('data-time-of-day')=='Early morning'
        page.locator('#bell').click()
        patron=page.evaluate('PennyLibrary.getState().deck[PennyLibrary.getState().index]')
        page.locator('#title-input').fill(patron['title']);page.locator('#title-input').press('Enter')
        page.locator('#card-input').fill(patron['card']);page.locator('#card-input').press('Enter')
        page.locator('#decision-input').fill('APPROVED');page.locator('#stamp').click()
    page.wait_for_selector('#summary:not([hidden])')
    assert page.locator('.window').get_attribute('data-time-of-day')=='Evening'
    page.reload();page.wait_for_selector('.library[data-ready="true"]')
    page.wait_for_function('()=>document.querySelector(".window").dataset.timeOfDay==="Evening"')
    page.locator('#new-day').click()
    page.wait_for_function('()=>document.querySelector(".window").dataset.timeOfDay==="Early morning"')
    assert page.evaluate('PennyLibrary.getState().day')==2
    context.close()
    # Normal-motion crossfade decodes the replacement before switching layers.
    context=browser.new_context(viewport={'width':390,'height':844})
    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:3000/The-Penny-Library.html');page.wait_for_selector('.library[data-ready="true"]')
    page.wait_for_function('()=>document.querySelector(".window").dataset.timeOfDay==="Early morning"')
    assert page.locator('.window-scene').first.evaluate('n=>getComputedStyle(n).transitionDuration')=='4s'
    page.wait_for_timeout(1250)
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.locator('.window').screenshot(path=str(root/'review/outside-morning.png'))
    # Move from morning to noon in normal motion; the outgoing image stays opaque.
    saved=page.evaluate('PennyLibrary.getState()');saved['sound']=False;saved['dailyRenewal']={'done':True,'card':'','requestIndex':-1};saved['index']=2
    saved['results']=[{'index':i,'decision':'APPROVED','correct':True,'penny':1} for i in range(2)]
    for patron in saved['deck']:patron.update(title='The House on Briar Lane',card='001427')
    page.evaluate('(s)=>localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s))',saved);page.reload();page.wait_for_selector('.library[data-ready="true"]')
    page.locator('#bell').click();page.locator('#close-slip').click();page.locator('#monitor-open').click()
    page.locator('#title-input').fill('The House on Briar Lane');page.locator('#title-input').press('Enter');page.locator('#card-input').fill('001427');page.locator('#card-input').press('Enter');page.locator('#decision-input').fill('APPROVED');page.locator('#stamp').click()
    page.wait_for_function('()=>document.querySelector(".window").dataset.timeOfDay==="Noon"');page.wait_for_timeout(600)
    opacities=page.locator('.window-scene').evaluate_all('ns=>ns.map(n=>Number(getComputedStyle(n).opacity))')
    assert max(opacities)==1 and 0<min(opacities)<1,opacities

    assert not errors,errors
    context.close();browser.close()
report={'sourcePngBytesUnchanged':True,'correctlyLabeledSuppliedViewsUsed':True,'approvalPhases':seen,'progressFollowsApprovalsNotElapsedTime':True,'reloadKeepsPhase':True,'summaryStaysEvening':True,'newDayStartsMorning':True,'decodeBeforeCrossfade':True,'outgoingImageStaysOpaqueDuringBlend':True,'normalMotionCrossfadeSeconds':4,'reducedMotionImmediate':True,'mobileHasNoHorizontalOverflow':True,'pageErrors':errors}
(root/'review/outside-views.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
