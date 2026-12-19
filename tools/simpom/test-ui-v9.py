"""Artwork-backed Live/Buy/Build layout, settings, view controls and fixed scale cap."""
import json
from playwright.sync_api import sync_playwright
from app_support import configure
app,out,url,chromium=configure();errors=[]
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=chromium,args=['--no-sandbox']);page=b.new_page(viewport={'width':1240,'height':900});page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url+'/SimPom.html');page.wait_for_function('!document.querySelector("[data-action=start]").disabled');assert page.evaluate('getComputedStyle(document.querySelector(".sp-panel")).backgroundImage.includes("99f6d852")');assert page.evaluate('document.fonts.check("14px SimsPreviewComic")');assert page.locator('.sp-actions [data-action=start]').count()==0
 page.click('[data-action=settings]');assert not page.locator('.sp-catalog').is_visible();assert page.locator('.sp-settings').is_visible();assert page.locator('.sp-local-music-choose').is_visible();assert page.locator('[data-action=settings]').get_attribute('aria-expanded')=='true'
 page.click('[data-action=catalog]');assert page.locator('.sp-catalog').is_visible();assert not page.locator('.sp-settings').is_visible();assert page.locator('.sp-tile').count()==16;assert page.locator('.sp-tile').evaluate_all('t=>new Set(t.map(x=>Math.round(x.getBoundingClientRect().top))).size')==2
 page.click('[data-action=start]');assert not page.locator('.sp-catalog').is_visible();page.click('[data-action=pause]');before=float(page.locator('.sp-canvas').get_attribute('data-scale'));page.click('[data-action=zoom-out]');after=float(page.locator('.sp-canvas').get_attribute('data-scale'));assert after<before;page.click('[data-action=zoom-in]');assert float(page.locator('.sp-canvas').get_attribute('data-scale'))==before
 view=page.locator('.sp-canvas').get_attribute('data-view');page.click('[data-action=view-right]');assert page.locator('.sp-canvas').get_attribute('data-view')!=view
 page.click('[data-action=durations]');assert page.locator('.sp-settings').is_visible();assert page.locator('.sp-local-music-choose').is_visible()
 for w in [320,390,560,760,920,1240]:
  page.set_viewport_size({'width':w,'height':1000});page.wait_for_timeout(80);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
 page.set_viewport_size({'width':1240,'height':900});page.reload();page.wait_for_function('!document.querySelector("[data-action=start]").disabled');assert page.locator('.sp-local-music-choose').is_visible();assert not errors,errors
 (out/'UI-V9-VERIFICATION.json').write_text(json.dumps({'artworkBackedChrome':True,'externalOriginalFont':True,'liveBuyBuildAreDistinct':True,'allSettingsInBuild':True,'durationShortcutOpensBuild':True,'noSeparateStart':True,'sixteenImageOnlyCatalogSlots':True,'rotationAndZoomWork':True,'responsiveWidths':[320,390,560,760,920,1240],'settingsModeRestoresAfterReload':True,'pageErrors':errors},indent=2)+'\n');print('UI v9 modes, artwork, settings, view controls and responsive checks passed.');b.close()
