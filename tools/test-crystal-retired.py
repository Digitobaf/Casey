from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
repo=Path(__file__).resolve().parents[1]
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.add_init_script("localStorage.setItem('caseysRoomCrystalBall:v1','{\"x\":0.4,\"y\":0.5}');localStorage.setItem('__retire_unrelated','retain')");pg.goto('http://127.0.0.1:3000/casey/');pg.wait_for_function('!!window.CaseyCorkBoard&&!!window.CaseyGratitudeFarm');assert pg.locator('#caseyCrystalBall,#caseyCrystalIcon,#caseyCrystalTask,#caseyCrystalStyles,#caseyCrystalProgram').count()==0;pg.locator('#startB').click();assert pg.locator('[data-crystal-menu]').count()==0
 assert pg.evaluate("localStorage.getItem('caseysRoomCrystalBall:v1')")=='{"x":0.4,"y":0.5}';assert pg.evaluate("localStorage.getItem('__retire_unrelated')")=='retain';assert pg.locator('#caseyAutomatonIcon').count()==1;assert not errors,errors;b.close()
report={'noCrystalDesktopIconWindowTaskOrModule':True,'noCrystalStartMenuItem':True,'archivedPositionKeyRetained':True,'unrelatedStorageRetained':True,'automatonStillPresent':True,'noPageErrors':True}
(repo/'tools/CRYSTAL-RETIRED-BROWSER-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
