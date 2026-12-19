from pathlib import Path
import subprocess,atexit,shutil,json
from playwright.sync_api import sync_playwright
w=Path('/workspace/penny-monitor-border');r=Path('/workspace/simpom-music/repo');server=subprocess.Popen(['python','-m','http.server','3011','--bind','127.0.0.1','--directory',str(w/'repro')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);atexit.register(lambda:(server.terminate(),server.wait()))
with sync_playwright()as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);page=b.new_page(reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 def instrument(route):
  text=(w/'supplied/assets/game.js').read_text();at="window.PennyLibrary=Object.freeze"
  hook="""window.__soundTest={buffers:sounds.buffers,run:async(cursor)=>{const p=state.deck.find(p=>bookStatus(p.title)==='CHECKED OUT');if(!p)throw Error('No checked out fixture');state.deck[0]={...p};state.index=0;state.results=[];state.completed=false;state.stage='ready';state.checks={title:true,card:false};decision.value='DENIED';state.reasonCursors.checkedOut=cursor;let selected;const original=sounds.play;sounds.play=(kind,file)=>{if(kind==='checkedOut')selected=file;return Promise.resolve()};await serve('DENIED');sounds.play=original;return{selected,cursor:state.reasonCursors.checkedOut,index:state.results[0].denialSoundIndex}}};\n"""
  route.fulfill(status=200,content_type='application/javascript',body=text.replace(at,hook+at))
 page.route('**/assets/game.js*',instrument);page.goto('http://127.0.0.1:3011/fixed.html?host=casey');page.wait_for_selector('.library[data-ready="true"]')
 decoded=page.evaluate('''()=>PENNY_LIBRARY_CONFIG.sounds.checkedOut.map(file=>{const b=__soundTest.buffers.get(file);if(!b)throw Error('Missing decoded revised sound '+file);const wave=b.getChannelData(0);let max=0;for(let i=0;i<wave.length;i++)max=Math.max(max,Math.abs(wave[i]));if(!Number.isFinite(max)||max===0)throw Error('Silent or invalid audio');return{file,duration:b.duration,peak:max}})''')
 steps=[page.evaluate('(i)=>__soundTest.run(i)',i)for i in range(6)];expected=page.evaluate('PENNY_LIBRARY_CONFIG.sounds.checkedOut');assert [s['selected']for s in steps]==expected+[expected[0]];assert [s['cursor']for s in steps]==list(range(1,7));assert not errors,errors;b.close()
report={'allFiveRevisedClipsDecodedInChromium':decoded,'actualUnmodifiedServeLogicCyclesAcrossFiveThenWraps':steps,'pageErrors':errors};(r/'tools/penny-library-cosmetic/audio-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'decodedClips':len(decoded),'cycleIndices':[x['index']for x in steps],'pageErrors':errors}))
