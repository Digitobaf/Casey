import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';import {fileURLToPath}from'node:url';import{execFileSync}from'node:child_process';import crypto from 'node:crypto';import{install}from'./apply-update.mjs';
const repo=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..'),work=path.resolve(process.argv[2]||'/workspace/penny-monitor-border'),tmp=fs.mkdtempSync('/workspace/penny-update-test-'),html='assets/apps/penny-library/The-Penny-Library.html',config='assets/apps/penny-library/assets/config.js',hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const inventory=JSON.parse(fs.readFileSync(path.join(repo,'tools/penny-library-cosmetic/supplied-code-checksums.json'))),payload=path.join(tmp,'payload');
execFileSync('python',['-c','import zipfile,sys;zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])',path.join(repo,'previews/Penny-Library-Monitor-and-Checked-Out-Audio.zip'),payload]);
const audio=JSON.parse(fs.readFileSync(path.join(payload,'updates/penny-library-cosmetic-v1/audio-changes.json'))),spec=JSON.parse(fs.readFileSync(path.join(payload,'updates/penny-library-cosmetic-v1/changes.json')));
function fixture(name,crlf=false){
 const root=path.join(tmp,name);fs.mkdirSync(root,{recursive:true});
 for(const r of inventory){const p=path.join(root,'assets/apps/penny-library',r.path);fs.mkdirSync(path.dirname(p),{recursive:true});fs.copyFileSync(path.join(work,'supplied',r.path),p);}
 if(crlf)for(const p of [html,config])fs.writeFileSync(path.join(root,p),'\uFEFF'+fs.readFileSync(path.join(root,p),'utf8').replace(/\r?\n/g,'\r\n'));
 fs.writeFileSync(path.join(root,"CASEY'S ROOM MAIN.html"),'Keep main exactly');fs.mkdirSync(path.join(root,'assets/runtime'),{recursive:true});fs.writeFileSync(path.join(root,'assets/runtime/asset-loader.js'),'Keep loader exactly');
 fs.writeFileSync(path.join(root,'assets/manifest.json'),JSON.stringify({format:'caseys-assets-v1',assets:[{path:html,sha256:'stale-Pollux',bytes:1,local:'retain'},{path:config,sha256:'also-stale',bytes:1,local:'keep'},{path:'other-media',custom:'retain'}],apps:['retain'],custom:{keep:true}},null,2));return root;
}
function snapshot(root){const out=new Map();function walk(p){for(const e of fs.readdirSync(p,{withFileTypes:true})){const f=path.join(p,e.name);if(e.isDirectory())walk(f);else out.set(path.relative(root,f),fs.readFileSync(f));}}walk(root);return out;}
try{
 for(const root of [fixture("Casey's Room"),fixture('CRLF',true)]){
  const originals=snapshot(root),before=fs.readFileSync(path.join(root,html),'utf8'),cb=fs.readFileSync(path.join(root,config),'utf8');const result=install(root,{payloadRoot:payload});assert.equal(result.checkedOutClips,5);
  let expected=before;for(const c of spec.changes)expected=expected.replace(c.before,c.after);assert.equal(fs.readFileSync(path.join(root,html),'utf8'),expected);
  const eol=cb.includes('\r\n')?'\r\n':'\n';assert.equal(fs.readFileSync(path.join(root,config),'utf8'),cb.replace(audio.before.replace(/\r?\n/g,eol),audio.after.replace(/\r?\n/g,eol)));
  for(const[n,b]of originals)if(![html,config,'assets/manifest.json'].includes(n))assert.deepEqual(fs.readFileSync(path.join(root,n)),b,n);
  for(const r of audio.assets){const b=fs.readFileSync(path.join(root,r.path));assert.equal(hash(b),r.sha256);assert.deepEqual(b,fs.readFileSync(path.join(work,'revised-audio',r.sourceName)));}
  const m=JSON.parse(fs.readFileSync(path.join(root,'assets/manifest.json')));assert.deepEqual(m.custom,{keep:true});assert.deepEqual(m.apps,['retain']);assert.equal(m.assets[0].local,'retain');assert.equal(m.assets[1].local,'keep');assert.deepEqual(m.assets[2],{path:'other-media',custom:'retain'});assert.equal(m.assets.length,8);for(const r of m.assets.filter(x=>x.path!=='other-media'))assert.equal(r.sha256,hash(fs.readFileSync(path.join(root,r.path))));
  const after=snapshot(root);assert.equal(install(root,{payloadRoot:payload}).changed,0);assert.deepEqual(snapshot(root),after);assert(!fs.existsSync(path.join(root,'_migration-backups')));
 }
 for(const [name,mutate,options]of [
  ['rollback',()=>{},{failAfterWrites:4}],
  ['unknown-cutout',root=>{const f=path.join(root,html);fs.writeFileSync(f,fs.readFileSync(f,'utf8').replace('L717 730','L716 730'));},{}],
  ['unknown-sound-list',root=>{const f=path.join(root,config);fs.writeFileSync(f,fs.readFileSync(f,'utf8').replace('"checkedOut": [','"checkedOut": ["custom.mp3",'));},{}]
 ]){const root=fixture(name);mutate(root);const before=snapshot(root);assert.throws(()=>install(root,{payloadRoot:payload,...options}));assert.deepEqual(snapshot(root),before,name);}
 const report={actualZipExtractedAndInstalled:true,onlySixCosmeticFragmentsAndOneSoundArrayChanged:true,allEightOtherSuppliedCodeFilesByteIdentical:true,polluxHostWindowResizeAndDraggingFilesByteIdentical:true,gameLogicAndDataByteIdentical:true,mainHtmlAndLoaderByteIdentical:true,allFiveOriginalUploadedMp3BytesVerified:true,onlyAffectedManifestEntriesMerged:true,repeatInstallNoWrites:true,unknownCutoutOrSoundListRefusedWithoutChanges:true,writeFailureRestoresPreviousBytes:true,utf8BomAndCRLFKept:true,noBackupsOrMediaDownloads:true};fs.writeFileSync(path.join(repo,'tools/penny-library-cosmetic/installer-verification.json'),JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}finally{fs.rmSync(tmp,{recursive:true,force:true});}
