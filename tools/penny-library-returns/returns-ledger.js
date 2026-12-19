/* Loaded before the lending game, so its catalog uses the persisted loan inventory. */
(()=>{'use strict';
 const C=window.PENNY_LIBRARY_CONFIG,D=window.PENNY_LIBRARY_DATA,catalog=window.PENNY_LIBRARY_BOOKS;if(!C||!D||!catalog)return;
 const key=C.storageKey+'.returns.v1',clone=x=>JSON.parse(JSON.stringify(x)),fold=x=>String(x??'').normalize('NFD').replace(/\p{M}/gu,'').replace(/[‘’＇]/g,"'").replace(/[“”＂]/g,'"').trim();
 const byTitle=new Map(catalog.map(b=>[fold(b.title),b])),names=D.patronNames||['A library patron'];
 let data;try{data=JSON.parse(localStorage.getItem(key));}catch{}
 if(data?.version!==1||!data.inventory||!Array.isArray(data.queue)||!data.plans)data={version:1,inventory:{},queue:[],plans:{},seen:[],selection:null,view:'loans'};
 data.seen=Array.isArray(data.seen)?data.seen:[];let checkedRef,coRef;
 function sync(){if(!checkedRef)return;for(const k of byTitle.keys()){checkedRef.delete(k);coRef.delete(k);}for(const[k,r]of Object.entries(data.inventory))if(r.out){checkedRef.add(k);coRef.add(k);}}
 function write(){localStorage.setItem(key,JSON.stringify(data));}
 function change(fn){const before=clone(data);try{const result=fn();write();sync();return result;}catch(error){data=before;sync();throw error;}}
 function borrow(request,day,index){const title=byTitle.get(fold(request.correctTitle||request.title))?.title;if(!title)return;const k=fold(title),id=day+':'+index+':'+k;if(data.seen.includes(id))return;data.seen.push(id);if(!data.inventory[k]?.out)data.inventory[k]={title,borrower:request.name,card:request.card,loanId:id,out:true,day};}
 let changed=false;for(const t of D.checkedOutTitles||[]){const book=byTitle.get(fold(t));if(book&&!data.inventory[fold(t)]){let h=0;for(const c of book.title)h=(Math.imul(h,31)+c.codePointAt(0))>>>0;data.inventory[fold(t)]={title:book.title,borrower:names[h%names.length],card:D.cardNumbers[h%D.cardNumbers.length],loanId:'initial:'+fold(t),out:true,day:0};changed=true;}}
 // Recover real borrowers for loans already approved in the current installed save.
 try{const saved=JSON.parse(localStorage.getItem(C.storageKey));for(const result of saved?.results||[])if(result.decision==='APPROVED'&&saved.deck?.[result.index]){const n=data.seen.length;borrow(saved.deck[result.index],saved.day,result.index);changed=changed||data.seen.length!==n;}}catch{}
 if(changed)try{write();}catch{}
 C.sounds=C.sounds||{};C.sounds.returnCheckIn="assets/sounds/returns/e8a2cca879208f6e40f29780.mp3";C.sounds.returnThud='assets/sounds/returns/d23c7ca1f5c5faf84886ea0f.mp3';
 function plan(day){if(data.plans[day])return;const reserved=new Set(data.queue.filter(q=>!q.done).map(q=>q.loanId)),pool=Object.values(data.inventory).filter(r=>r.out&&!reserved.has(r.loanId));
  const shuffled=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;};
  const count=Math.min(pool.length,2+Math.floor(Math.random()*3)),slots=shuffled([1,2,3,4,5,6,7,8,9]).slice(0,count).sort((a,b)=>a-b),chosen=shuffled(pool).slice(0,count),ids=[];
  chosen.forEach((r,i)=>{const id='return:'+r.loanId;ids.push(id);data.queue.push({id,loanId:r.loanId,title:r.title,borrower:r.borrower,card:r.card||'',day,slot:slots[i],frame:Math.floor(Math.random()*(C.art.loanBooks?.frames.length||10)),arrived:false,onStack:false,done:false});});data.plans[day]={count,ids};
 }
 const api={
  registerCatalog(checked,co){checkedRef=checked;coRef=co;sync();},
  recordLoan(request,day,index){try{change(()=>borrow(request,day,index));}catch{document.dispatchEvent(new CustomEvent('penny-returns-save-error'));}},
  progress(day,served,completed){let arrivals=[];const dirty=!data.plans[day]||data.queue.some(q=>q.day===day&&!q.arrived&&(completed||q.slot<=served));if(!dirty)return arrivals;
   return change(()=>{plan(day);for(const q of data.queue)if(q.day===day&&!q.arrived&&(completed||q.slot<=served)){q.arrived=true;arrivals.push(q.id);}return arrivals;});},
  collect(){return change(()=>{for(const q of data.queue)if(q.arrived&&!q.done)q.onStack=true;return clone(data.queue.filter(q=>q.arrived&&!q.done));});},
  snapshot:()=>clone(data),fold,
  select(id){return change(()=>{const q=data.queue.find(q=>q.id===id&&q.onStack&&!q.done);if(!q)throw Error('This return is no longer in the stack.');if(data.selection?.id!==id)data.selection={id,title:'',name:'',titleConfirmed:false};return clone(data.selection);});},
  draft(patch){return change(()=>{if(data.selection)Object.assign(data.selection,patch);});},
  closeSlip(){if(data.selection)change(()=>{data.selection=null;});},
  checkIn(id,title,name){return change(()=>{const q=data.queue.find(q=>q.id===id&&q.arrived&&q.onStack&&!q.done);if(!q)throw Error('This return has already been processed.');if(fold(title)!==fold(q.title))throw Error('Type the title shown on the return slip.');if(fold(name)!==fold(q.borrower))throw Error('Type the borrower’s name shown on the return slip.');const loan=data.inventory[fold(q.title)];if(!loan?.out||loan.loanId!==q.loanId)throw Error('This loan is no longer checked out.');loan.out=false;q.done=true;data.selection=null;return{title:q.title,borrower:q.borrower};});},
  view(value){if(data.view!==value)change(()=>{data.view=value;});},
  dismissTea(day){if(data.teaDismissedDay!==day)change(()=>{data.teaDismissedDay=day;});}
 };
 window.PennyLibraryReturns=Object.freeze(api);
 addEventListener('storage',e=>{if(e.key!==key||!e.newValue)return;try{const next=JSON.parse(e.newValue);if(next.version===1&&next.inventory&&Array.isArray(next.queue)){data=next;sync();}}catch{}});
})();
