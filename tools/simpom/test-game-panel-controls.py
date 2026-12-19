import sys,json
from pathlib import Path

from app_support import configure
from playwright.sync_api import sync_playwright
app,out,url,chromium=configure()
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=chromium,args=['--no-sandbox']);page=b.new_page(viewport={'width':1100,'height':850});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url+'/SimPom.html');page.wait_for_function('!document.querySelector(".sp-live-mode").disabled');page.click('.sp-build');assert page.locator('.sp-step').count()==8
 page.get_by_role('button',name='Increase Focus minutes',exact=True).click();assert page.locator('[data-duration=focus]').input_value()=='26';assert page.locator('.sp-clock').inner_text()=='26:00'
 page.get_by_role('button',name='Decrease Focus minutes',exact=True).click();assert page.locator('.sp-clock').inner_text()=='25:00'
 page.locator('[data-duration=break]').fill('0.05');page.locator('[data-duration=break]').press('Tab');page.get_by_role('button',name='Decrease Break minutes',exact=True).click();assert page.locator('[data-duration=break]').input_value()=='0.05'
 page.locator('.sp-cycles').fill('12');page.locator('.sp-cycles').press('Tab');page.get_by_role('button',name='Increase Sessions before long break',exact=True).click();assert page.locator('.sp-cycles').input_value()=='12'
 page.locator('.sp-music-enabled').uncheck();assert not page.locator('.sp-music-enabled').is_checked();page.locator('.sp-volume').fill('0.3');page.locator('.sp-volume').dispatch_event('input');page.click('[data-action=volume-up]');assert page.locator('.sp-volume').input_value()=='0.4'
 page.click('.sp-buy');page.click('[data-action=next]');assert page.locator('.sp-page-label').inner_text()=='2 / 8';page.click('[data-action=prev]');assert page.locator('.sp-page-label').inner_text()=='1 / 8';page.click('.sp-catalog-close');assert not page.locator('.sp-catalog').is_visible();page.click('.sp-build');page.click('.sp-close');assert not page.locator('.sp-settings').is_visible()
 page.reload();page.wait_for_function('!document.querySelector(".sp-live-mode").disabled');page.click('.sp-build');assert page.locator('.sp-step').count()==8;assert page.locator('.sp-cycles').input_value()=='12';assert page.locator('[data-duration=break]').input_value()=='0.05';assert not page.locator('.sp-music-enabled').is_checked();assert page.locator('.sp-volume').input_value()=='0.4';assert not errors,errors
 report={'spinnerEditsUpdateTimer':True,'spinnerBoundsRespected':True,'checkboxAndVolumeControlsWork':True,'bothPagingDirectionsWork':True,'bothCloseButtonsWork':True,'settingsPersist':True,'eightSpinnersAfterReload':True,'pageErrors':errors};(out/'game-controls.json').write_text(json.dumps(report,indent=2));print(json.dumps(report));b.close()
