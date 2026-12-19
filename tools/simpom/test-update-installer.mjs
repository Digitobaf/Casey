import fs from'node:fs';import path from'node:path';import assert from'node:assert/strict';import crypto from'node:crypto';import{install}from'./install-update.mjs';
if(!process.argv[2])throw Error('Usage: node test-update-installer.mjs <prepared-fixtures-directory>');
const work=path.resolve(process.argv[2]),hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
for(const kind of['unknown','corrupt','rollback','success']){
 const root=path.join(work,'install-'+kind),config=JSON.parse(fs.readFileSync(path.join(root,'updates/simpom-v9/install.json'),'utf8')),names=['SimPom.html','player.js','style.css','objects.js','behaviors.js'],before=new Map(names.map(n=>[n,hash(path.join(root,n))]));
 if(kind==='unknown'||kind==='corrupt'){
  assert.throws(()=>install(root),kind==='unknown'?/cannot safely merge/:/checksum mismatch/);for(const[n,h]of before)assert.equal(hash(path.join(root,n)),h);assert(!fs.existsSync(path.join(root,'_simpom-backups')));
 }else if(kind==='rollback'){
  const copy=fs.copyFileSync;let failed=false;fs.copyFileSync=(a,b,...rest)=>{if(!failed&&a.includes(path.join('updates','simpom-v9'))&&b===path.join(root,'style.css')){failed=true;throw Error('Simulated copy failure');}return copy(a,b,...rest);};
  try{assert.throws(()=>install(root),/Simulated copy failure/);}finally{fs.copyFileSync=copy;}
  for(const[n,h]of before)assert.equal(hash(path.join(root,n)),h);assert(!fs.existsSync(path.join(root,'catalog-music.js')));
 }else{
  install(root);for(const item of config.runtime)assert.equal(hash(path.join(root,item.path)),item.sha256);const backups=fs.readdirSync(path.join(root,'_simpom-backups'));assert.equal(backups.length,1);assert.equal(hash(path.join(root,'_simpom-backups',backups[0],'style.css')),before.get('style.css'));install(root);assert.equal(fs.readdirSync(path.join(root,'_simpom-backups')).length,1);
 }
}
fs.writeFileSync(path.join(work,'reports/INSTALL-VERIFICATION.json'),JSON.stringify({oldStylesheetMismatchRepaired:true,matchingRuntimeInstalled:true,originalCodeBackedUp:true,unknownNewerCodePreserved:true,corruptMediaStopsBeforeCodeChanges:true,copyFailureRollsBackCode:true,idempotent:true},null,2)+'\n');console.log('Update installer passed all four upgrade/failure cases.');
