import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {DIRECT_REACTIONS,patchVoice,install} from './aim-direct-reactions.mjs';

const voice=fs.readFileSync(new URL('../aim-local/character-voice.mjs',import.meta.url),'utf8');
const previous=voice.replace(' '+DIRECT_REACTIONS,'');

test('the new rule is the only change and preserves newer voice edits and CRLF',()=>{
  assert.equal(patchVoice(previous),voice);
  const newer='\uFEFF'+previous.replace('export const REPLY_TOKEN_BUDGET = 2048;','export const REPLY_TOKEN_BUDGET = 4096;').replace('These delivery corrections override','A newer local delivery preference. These delivery corrections override').replaceAll('\n','\r\n')+'\r\n// Keep newer Pollux voice edits.\r\n';
  const updated=patchVoice(newer);
  assert.equal(updated.replace(' '+DIRECT_REACTIONS,''),newer);
  assert.equal(patchVoice(updated),updated);
});

test('installation patches the actual module and leaves profiles, Tavily and private files alone',()=>{
  const root=fs.mkdtempSync(path.join(os.tmpdir(),'aim-direct-reactions-'));
  try{
    fs.mkdirSync(path.join(root,'aim-local'));
    const module=path.join(root,'aim-local/character-voice.mjs');
    const localVoice=previous+'\n// Newer local voice additions\n';fs.writeFileSync(module,localVoice);
    const protectedFiles={'aim-local/server.mjs':"// Pollux Tavily additions\nconst current=CharacterVoice.ATTENTIVE_REPLY_INSTRUCTION;\n",'aim-local/abby-profile.txt':Buffer.from('\uFEFFPRIVATE ABBY PROFILE','utf16le'),'aim-local/mercer-profile.txt':'PRIVATE MERCER PROFILE','aim-local/.env':'PRIVATE TEST KEY','Caseys-Room-with-Mood-Ring.html':'NEWER INSTALLED HTML','aim-local/web-search.mjs':'NEWER TAVILY HELPER','saved-chat-fixture.json':'EXISTING CONVERSATIONS'};
    for(const[n,b]of Object.entries(protectedFiles))fs.writeFileSync(path.join(root,n),b);
    const result=install(root);
    assert.equal(fs.readFileSync(module,'utf8').replace(' '+DIRECT_REACTIONS,''),localVoice);
    assert.equal(fs.readFileSync(path.join(result.backup,'character-voice.mjs'),'utf8'),localVoice);
    for(const[n,b]of Object.entries(protectedFiles))assert.deepEqual(fs.readFileSync(path.join(root,n)),Buffer.from(b));
    assert(install(root).alreadyApplied);assert.equal(fs.readdirSync(path.join(root,'_migration-backups')).length,1);
  }finally{fs.rmSync(root,{recursive:true,force:true});}
});

test('unrecognized instruction layouts and invalid JavaScript stop before changes',()=>{
  for(const text of ['export const ATTENTIVE_REPLY_INSTRUCTION = "Different future format";',previous+'\ninvalid JavaScript {']){
    const root=fs.mkdtempSync(path.join(os.tmpdir(),'aim-direct-reactions-'));
    try{
      fs.mkdirSync(path.join(root,'aim-local'));
      fs.writeFileSync(path.join(root,'aim-local/server.mjs'),'const rule=CharacterVoice.ATTENTIVE_REPLY_INSTRUCTION;');
      const module=path.join(root,'aim-local/character-voice.mjs');fs.writeFileSync(module,text);
      assert.throws(()=>install(root),/No files changed/);
      assert.equal(fs.readFileSync(module,'utf8'),text);assert(!fs.existsSync(path.join(root,'_migration-backups')));
    }finally{fs.rmSync(root,{recursive:true,force:true});}
  }
});
