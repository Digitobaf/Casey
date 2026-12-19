"""TV screen contours stay vector-clipped and cabinet pixels stay fixed."""
import json
from app_support import configure
from playwright.sync_api import sync_playwright
app,out,url,chromium=configure();errors=[]
with sync_playwright()as p:
 browser=p.chromium.launch(executable_path=chromium,args=['--no-sandbox','--disable-dev-shm-usage']);page=browser.new_page(viewport={'width':1100,'height':850});page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url+'/SimPom.html');page.wait_for_function('window.SimPomRenderer&&window.SIMPOM_MOTION')
 result=page.evaluate('''async()=>{
 const R=SimPomRaster,c=document.createElement('canvas');c.style='position:fixed;left:0;top:0;width:500px;height:500px';document.body.append(c);const rr=SimPomRenderer.create({canvas:c,objects:SIMS_OBJECTS,behaviors:SIMS_BEHAVIORS,upscales:SIMS_UPSCALES,motion:SIMPOM_MOTION}),result=[];
 for(const id of ['1b833d24','5fa381c1','fc8d548b','c192dacc']){const o=SIMS_OBJECTS.find(o=>o.id===id),b=SIMS_BEHAVIORS[id];if(!b.render.smoothScreen)throw Error('No smooth contour '+id);await rr.prepare(o);
 for(const v of R.objectViews(o)){const steps=b.active.steps;rr.draw(o,steps[0],v,{enhanced:true,activity:'active'});const w=c.width,h=c.height,first=c.getContext('2d').getImageData(0,0,w,h).data;const mask=R.canvas(w,h),x=mask.getContext('2d'),box=SIMPOM_MOTION[id].fitBounds[v],scale=Number(c.dataset.scale),points=b.render.nativeRegions[v];x.translate(w/2-(box.x+box.width/2)*scale,h/2-(box.y+box.height/2)*scale);x.scale(scale,scale);if(points.length){const path=R.polygon(points);x.fill(path);x.lineWidth=4;x.stroke(path);}const allowed=x.getImageData(0,0,w,h).data;let bodyChanges=0,screenChanges=0;for(const s of steps.slice(1)){rr.draw(o,s,v,{enhanced:true,activity:'active'});const pixels=c.getContext('2d').getImageData(0,0,w,h).data;for(let i=0;i<w*h;i++){if([0,1,2,3].some(k=>pixels[i*4+k]!==first[i*4+k])){if(allowed[i*4+3])screenChanges++;else bodyChanges++;}}}if(bodyChanges)throw Error(id+' '+v+' cabinet changed '+bodyChanges);if(points.length&&!screenChanges)throw Error(id+' '+v+' screen did not animate');result.push({id,view:v,bodyChanges,screenChanges,vectorContour:points.length>0});}}
 c.remove();return result;
 }''')
 assert not errors,errors;(out/'TV-EDGES-VERIFICATION.json').write_text(json.dumps({'checks':result,'pageErrors':errors},indent=2)+'\n');print('Verified smooth contours and fixed TV bodies:',len(result),'view checks')
 browser.close()
