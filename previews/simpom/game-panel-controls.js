/* Numeric editing with the original game spinner art; timer logic stays in player.js. */
(()=>{const root=document.querySelector('#sims-pomodoro-preview');
const music=root.querySelector('.sp-local-music-choose');if(music)music.textContent='Music…';
document.addEventListener('keydown',e=>{if(e.key!=='Escape'||e.defaultPrevented)return;if(!root.querySelector('.sp-settings').hidden){root.querySelector('.sp-build').click();root.querySelector('.sp-build').focus();e.preventDefault();}else if(!root.querySelector('.sp-catalog').hidden){root.querySelector('.sp-buy').click();root.querySelector('.sp-buy').focus();e.preventDefault();}});
for(const input of root.querySelectorAll('[data-duration],.sp-cycles')){
 const wrap=document.createElement('span');wrap.className='sp-number-wrap';input.before(wrap);wrap.append(input);
 for(const [delta,label,cls]of [[1,'Increase','up'],[-1,'Decrease','down']]){
  const b=document.createElement('button');b.type='button';b.className='sp-step sp-step-'+cls;b.setAttribute('aria-label',label+' '+input.getAttribute('aria-label'));b.title=b.getAttribute('aria-label');b.onclick=()=>{const value=Number(input.value)||0,min=Number(input.min),max=Number(input.max);input.value=String(Math.max(min,Math.min(max,Math.round((value+delta)*100)/100)));input.dispatchEvent(new Event('change',{bubbles:true}));};wrap.append(b);
 }
}
})();
