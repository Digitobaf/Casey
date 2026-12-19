import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.dirname(fileURLToPath(import.meta.url)),context={window:{}};
vm.createContext(context);
for(const file of ['config.js','data.js','real-books.js'])vm.runInContext(fs.readFileSync(path.join(root,'assets',file),'utf8'),context);
const source=fs.readFileSync(path.join(root,'assets/game.js'),'utf8');
// Exercise the production generator in isolation, before browser/audio setup.
vm.runInContext(source.replace('let state;','window.poolTest={makeDay,requestFor,characters,random,restoreTitlePool,snapshotTitlePool,requestTitleKey,drawTitleKeys,bookStatus};return;let state;'),context);
const api=context.window.poolTest,canonical=s=>s.normalize('NFC').replace(/[‘’＇]/g,"'").replace(/[“”＂]/g,'"');
const main=new Set(context.window.PENNY_LIBRARY_BOOKS.map(b=>canonical(b.title))),outside=new Set(context.window.PENNY_LIBRARY_DATA.unknownTitles.map(canonical));
assert.equal(main.size,1001);assert.equal(outside.size,334);assert.equal([...outside].filter(t=>main.has(t)).length,0);assert.equal(api.drawTitleKeys.size,1335);
let pool=api.restoreTitlePool();const cycles=new Map(),byKind=new Map();let requests=0,serializedReloads=0,lastPatron='',lastCycle=1;const renewalPositions=new Set();
for(let day=1;day<=410;day++){
 const deck=api.makeDay(day,day*1234,lastPatron,pool);assert(deck.some(p=>p.dailyRenewalCandidate),`No renewal candidate on day ${day}`);renewalPositions.add(deck.findIndex(p=>p.dailyRenewalCandidate));assert.notEqual(deck[0].patronId,lastPatron);assert.equal(new Set(deck.map(api.requestTitleKey)).size,deck.length);lastPatron=deck.at(-1).patronId;
 for(const request of deck){const cycle=request.titleCycle,key=api.requestTitleKey(request);assert(cycle>=lastCycle,'Presentation crossed backward over a title-cycle boundary');lastCycle=cycle;if(!cycles.has(cycle)){cycles.set(cycle,new Set());byKind.set(cycle,{known:0,unknown:0});}assert(!cycles.get(cycle).has(key),`Repeated ${key} in cycle ${cycle}`);cycles.get(cycle).add(key);byKind.get(cycle)[request.kind==='unknown'?'unknown':'known']++;requests++;}
 if(day%3===0){pool=api.restoreTitlePool(JSON.parse(JSON.stringify(api.snapshotTitlePool(pool))));serializedReloads++;}
}
assert.equal(renewalPositions.size,10);
for(const cycle of [1,2,3]){assert.equal(cycles.get(cycle).size,1335);assert.deepEqual(byKind.get(cycle),{known:1001,unknown:334});}
// A typo and its correction count as one book; card/person identity is unchanged.
assert.equal(api.requestTitleKey({title:'The Hous on Briar Lane',correctTitle:'The House on Briar Lane'}),'The House on Briar Lane');
let fairPool=api.restoreTitlePool(),patronHistory={},previousPatron='';
for(let day=1;day<=400;day++){
 const deck=api.makeDay(day,day*93,previousPatron,fairPool,patronHistory);
 assert(deck.some(p=>p.dailyRenewalCandidate),`Fair rotation lost renewal on day ${day}`);
 assert.notEqual(deck[0].patronId,previousPatron);assert.equal(new Set(deck.map(p=>p.patronId)).size,10);
 for(const p of deck){const unavailable=api.bookStatus(p.correctTitle||p.title)!=='AVAILABLE';if(patronHistory[p.patronId]?.needsAvailable)assert.equal(api.bookStatus(p.title),'AVAILABLE',`Next visit still has an unavailable or misspelled title for ${p.name}`);assert(!(patronHistory[p.patronId]?.needsAvailable&&unavailable),`Back-to-back unavailable books for ${p.name}`);patronHistory[p.patronId]={needsAvailable:unavailable};}
 previousPatron=deck.at(-1).patronId;
}
const report={catalogDistinctTitles:1001,outsideDistinctTitles:334,totalDistinctTitles:1335,requestsGenerated:requests,fairPatronRotationDays:400,noConsecutiveUnavailableBooksForPatron:true,dailyRenewalSurvivesFairRotation:true,completeCyclesWithoutRepeats:3,serializationReloads:serializedReloads,perCycle:[...cycles].map(([cycle,seen])=>({cycle,distinctTitles:seen.size,...byKind.get(cycle)})),dayBoundaryPatronRulePreserved:true,guaranteedRenewalCandidateOnEveryGeneratedDay:true,renewalPositions:[...renewalPositions].sort((a,b)=>a-b),titleCyclesStayInPresentationOrder:true,typoUsesOriginalTitleIdentity:true};
fs.writeFileSync(path.join(root,'review/title-pool.json'),JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
