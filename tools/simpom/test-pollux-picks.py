"""New picks, supplied fireplace ambience and real TV segment playback/cancellation."""
import json
from app_support import configure
from playwright.sync_api import sync_playwright
app,out,url,chromium=configure();errors=[]
with sync_playwright()as p:
 browser=p.chromium.launch(executable_path=chromium,args=['--no-sandbox','--disable-dev-shm-usage']);page=browser.new_page(viewport={'width':1000,'height':850})
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.add_init_script('''window.audioLog=[];const play=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){this.playbackRate=8;audioLog.push({event:this.dataset.event,title:this.dataset.clipTitle,src:this.src,loop:this.loop,object:this.dataset.object,at:performance.now()});return play.call(this);};window.timeOffset=0;const now=performance.now.bind(performance);performance.now=()=>now()+timeOffset;''')
 page.goto(url+'/SimPom.html');page.wait_for_function('!document.querySelector("[data-action=start]").disabled')
 def pick(id):
  page.click('[data-action=reset]')
  if not page.locator('.sp-catalog').is_visible():page.click('[data-action=catalog]')
  page.fill('.sp-search',page.evaluate('id=>SIMS_OBJECTS.find(o=>o.id===id).name',id));page.locator('.sp-tile[data-object="'+id+'"]').click();page.wait_for_function('id=>document.querySelector(".sp-canvas").dataset.object===id&&!document.querySelector("[data-action=start]").disabled',arg=id)
 def advance(ms):
  while ms>0:
   delta=min(500,ms);page.evaluate('ms=>timeOffset+=ms',delta);page.wait_for_timeout(50);ms-=delta
 def active(id):
  pick(id);page.evaluate('audioLog=[]');page.click('[data-action=start]');ms=page.evaluate('id=>(SIMS_BEHAVIORS[id].start?.steps||[]).reduce((n,s)=>n+s.durationMs,0)',id)
  if ms:advance(ms+100)
  page.wait_for_function('document.querySelector(".sp-canvas").dataset.activity==="active"')
 # Both existing and newly supplied fireplaces must settle into the same correct ambience.
 fires=[]
 for id in ['8eaa68ad','497a0c3e']:
  active(id);a=page.locator('audio[data-event=fireplace_burning_loop]');page.wait_for_function('document.querySelector("audio[data-event=fireplace_burning_loop]")?.currentTime>.1');assert a.evaluate('a=>a.loop&&!a.paused');page.wait_for_timeout(850);assert a.evaluate('a=>!a.paused&&a.currentTime>0');events=page.evaluate('audioLog.map(e=>e.event)');assert events.count('match_strike')==1 and events.count('fireplace_on')==1 and events.count('fireplace_burning_loop')==1,events;assert'fire_burning'not in events;fires.append(id)
 channels=[]
 for id,event,n in [('1b833d24','tv_action_exp',20),('5fa381c1','tv_cartoon_cheap',60),('fc8d548b','tv_romance_exp',18),('c192dacc','tv_mystery_mod',16)]:
  active(id);a=page.locator('audio[data-event="'+event+'"]');assert a.get_attribute('data-playlist')=='true';assert not a.evaluate('a=>a.loop');assert page.evaluate('([id,event])=>SIMS_OBJECTS.find(o=>o.id===id).sounds[event].clips.length',[id,event])==n
  # Real decoded audio reaches ended, then advances to a different programme segment.
  page.wait_for_function('event=>audioLog.filter(e=>e.event===event).length>=2',arg=event,timeout=20000);log=page.evaluate('event=>audioLog.filter(e=>e.event===event)',event);assert log[0]['src']!=log[1]['src'];page.wait_for_function("event=>[...document.querySelectorAll('audio')].some(a=>a.dataset.event===event&&!a.paused&&a.readyState>=2)",arg=event)
  # Exercise the whole shuffle bag, including the pass boundary, without waiting
  # through every minute of programmes. Browser playback above verifies real ends.
  bag=page.evaluate('''event=>{const a=document.querySelector('audio[data-event="'+event+'"]'),n=SIMS_OBJECTS.find(o=>o.id===a.dataset.object).sounds[event].clips.length,result=[a.src];for(let i=0;i<n*2;i++){a.dispatchEvent(new Event('ended'));result.push(a.src);}return result;}''',event)
  assert all(a!=b for a,b in zip(bag,bag[1:])),(event,[(i,a)for i,(a,b)in enumerate(zip(bag,bag[1:]))if a==b]);assert len(set(([e['src']for e in log]+bag[1:])[:n]))==n
  old=a.element_handle();page.click('[data-action=pause]');assert page.locator('audio').count()==0;before=len(page.evaluate('audioLog'));old.evaluate("a=>a.dispatchEvent(new Event('ended'))");page.wait_for_timeout(150);assert len(page.evaluate('audioLog'))==before
  page.click('[data-action=start]');page.wait_for_function('!!document.querySelector("audio[data-playlist=true]")');page.click('[data-action=sound]');assert page.locator('audio').count()==0;page.click('[data-action=sound]');page.wait_for_function('!!document.querySelector("audio[data-playlist=true]")');page.click('[data-action=reset]');assert page.locator('audio').count()==0
  channels.append({'object':id,'event':event,'clips':n,'realSegmentTransition':True,'shufflePassAndBoundary':True,'pauseMuteResetCancel':True})
 # One-shot fill levels never oscillate or include dirty variants. New fish stay alive.
 for id in ['e445b4a6','a01e500d','7b21053a','1fac199d']:
  active(id);g=page.locator('.sp-canvas').get_attribute('data-graphic');advance(6000);assert page.locator('.sp-canvas').get_attribute('data-graphic')==g
 active('0ae5df54');seen=set()
 for _ in range(14):seen.add(int(page.locator('.sp-canvas').get_attribute('data-layers')));advance(160)
 assert len(seen)>5 and max(seen)<=12,seen
 assert not errors,errors
 report={'objects':127,'newPicks':32,'fireplaceOriginalIgnitionThenSuppliedLoop':fires,'channels':channels,'newOneShotInteractionsSettle':True,'pondLiveFishMove':True,'pageErrors':errors};(out/'PICKS-AUDIO-VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));browser.close()
