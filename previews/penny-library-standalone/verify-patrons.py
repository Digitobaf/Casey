"""Behavioral checks for named portraits, varied heights and preserved drafts."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib,json,shutil
root=Path(__file__).resolve().parent
manifest=json.loads((root/'review/patron-import.json').read_text())
manifest['sprites']+=json.loads((root/'review/patron-second-batch-import.json').read_text())['sprites']
assert len(manifest['sprites'])==50
for sprite in manifest['sprites']:
    assert hashlib.sha256((root/sprite['file']).read_bytes()).hexdigest()==sprite['sha256']
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    context=browser.new_context(viewport={'width':900,'height':1100},reduced_motion='reduce')
    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:3000/The-Penny-Library.html');page.wait_for_selector('.library[data-ready="true"]')
    gen=page.evaluate('''()=>{
      const roster=PennyLibrary.getCharacters(),seen=new Set();let unique=true,matched=true;
      for(let seed=0;seed<200;seed++){
        const day=PennyLibrary.generateDay(3,seed);
        unique&&=new Set(day.map(p=>p.patronId)).size===10;
        for(const p of day){seen.add(p.patronId);matched&&=roster.some(c=>c.id===p.patronId&&c.name===p.name&&c.art===p.art);}
      }
      return{count:roster.length,unique,matched,seen:seen.size,deterministic:JSON.stringify(PennyLibrary.generateDay(3,91))===JSON.stringify(PennyLibrary.generateDay(3,91))};
    }''')
    assert gen=={'count':50,'unique':True,'matched':True,'seen':50,'deterministic':True},gen
    # Upgrade an actual waiting legacy request with a partially typed card number.
    fixture=page.evaluate('PennyLibrary.getState()');fixture['day']=4;fixture['index']=1
    fixture['results']=[{'index':0,'decision':'APPROVED','correct':True,'penny':1}]
    fixture['stage']='card';fixture['checks']={'title':True,'card':False}
    fixture['deck'][0]['name']='Historical visitor'
    for item in fixture['deck']:item.pop('patronId',None)
    fixture['deck'][1]['title']='The House on Briar Lane';fixture['deck'][1]['card']='001427'
    fixture['draft']={'title':'The House on Briar Lane','card':'001','decision':''}
    page.evaluate('(s)=>{localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s));localStorage.setItem("other-program-retained","yes");}',fixture)
    page.reload();page.wait_for_selector('.library[data-ready="true"]')
    upgraded=page.evaluate('PennyLibrary.getState()')
    assert upgraded['index']==1 and all(upgraded['draft'][k]==v for k,v in fixture['draft'].items()) and upgraded['results']==fixture['results']
    assert upgraded['deck'][0]['name']=='Historical visitor'
    assert upgraded['checks']==fixture['checks'] and page.locator('#card-input').input_value()=='001'
    assert len({p['patronId'] for p in upgraded['deck'][1:]})==9
    for before,after in zip(fixture['deck'],upgraded['deck']):
        assert (before['title'],before['card'],before['slipSeed'])==(after['title'],after['card'],after['slipSeed'])
    identities=[p.get('patronId') for p in upgraded['deck']]
    page.reload();page.wait_for_selector('.library[data-ready="true"]')
    assert [p.get('patronId') for p in page.evaluate('PennyLibrary.getState().deck')]==identities
    assert page.evaluate('localStorage.getItem("other-program-retained")')=='yes'
    context.close()
    # Load every original sprite and inspect height calibration in the comparison view.
    context=browser.new_context(viewport={'width':1400,'height':1900})
    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:3000/review/patron-height-review.html')
    page.wait_for_function('()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0)')
    assert page.locator('figure').count()==50 and page.locator('.patron').count()==50
    silhouettes=page.locator('.patron').evaluate_all('''ns=>ns.map((n,i)=>{
       const p=Object.values(PENNY_LIBRARY_CONFIG.patronLayout)[i],r=n.getBoundingClientRect(),w=n.parentElement.getBoundingClientRect();
       return{name:n.alt,height:r.height*(p.bounds[3]-p.bounds[1])/p.size[1]/w.height,bottom:(r.top+r.height*p.bounds[3]/p.size[1]-w.top)/w.height,aspect:r.width/r.height,native:n.naturalWidth/n.naturalHeight};
    })''')
    by_name={r['name']:r for r in silhouettes}
    assert by_name['Charlotte Wainwright']['height']<by_name['Liam York']['height']<by_name['Alex Foster']['height']
    assert by_name['Harry Gable']['height']<by_name['Thomas Cavendish']['height']
    assert by_name['Jane Exton']['height']<by_name['Oscar Watkins']['height']<by_name['Walter Chu']['height']
    assert by_name['Victoria Herbert']['height']<by_name['Celeste Campbell']['height']
    assert len({round(r['height'],2) for r in silhouettes})>8
    assert all(abs(r['bottom']-1)<.005 and abs(r['aspect']-r['native'])<.005 for r in silhouettes)
    alex=page.locator('.patron[alt="Alex Foster"]')
    assert 'alex-foster-outline' in alex.evaluate('n=>getComputedStyle(n).clipPath')
    assert not errors,errors
    context.close();browser.close()
report={'originalPngChecksumsVerified':50,'all50ImagesLoad':True,'nameAndPortraitStayPaired':True,'tenDistinctPatronsPerDayOver200Seeds':True,'all50AppearInGeneratedDays':True,'seededGenerationRemainsDeterministic':True,'childrenHaveLowerVisibleHeights':True,'adultsHaveVariedHeights':True,'allPortraitsPreserveAspectRatio':True,'allVisibleBottomEdgesMeetCounter':True,'alexOpaqueBackgroundDisplayClippedWithoutFileChanges':True,'legacyWaitingRequestsGainPortraitsWithoutLosingBookCardOrDraft':True,'completedNamesAndDecisionsPreserved':True,'reloadKeepsPortraitIdentities':True,'unrelatedStorageUnchanged':True,'pageErrors':errors}
(root/'review/patron-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
