/* Add a narrow shared delivery correction to the actual installed voice file. */
import fs from 'node:fs';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

export const DIRECT_REACTIONS = `Direct reactions: avoid canned sincerity fillers such as "that's honestly...", "honestly...", "to be honest...", "genuinely...", and "not gonna lie..." when they merely introduce or intensify a reaction. State the actual opinion or feeling directly, with a specific reason when useful. Do not replace them with a new stock opener such as "actually", "truly", or "really", or make every response a generic validation. Ordinary uses that add meaning, including discussion of honesty or quoting someone, are fine. Keep this character's warmth, humor and individual voice. Do not copy these filler habits from profile examples or earlier replies.`;

export function patchVoice(source) {
  if (source.includes(DIRECT_REACTIONS)) return source;
  const matches=[...source.matchAll(/^export\s+const\s+ATTENTIVE_REPLY_INSTRUCTION\s*=\s*`/gm)];
  if (matches.length!==1) throw Error('The installed final delivery rule was not recognized. No files changed.');
  const start=matches[0].index+matches[0][0].length;
  let escaped=false;
  for(let i=start;i<source.length;i++) {
    const c=source[i];
    if(escaped){escaped=false;continue;}
    if(c==='\\'){escaped=true;continue;}
    if(c==='$'&&source[i+1]==='{') throw Error('The installed delivery rule needs a merge. No files changed.');
    if(c==='`') {
      if(!/^\s*;/.test(source.slice(i+1))) throw Error('The installed delivery rule needs a merge. No files changed.');
      return source.slice(0,i)+' '+DIRECT_REACTIONS+source.slice(i);
    }
  }
  throw Error('The installed delivery rule is incomplete. No files changed.');
}

export function install(root) {
  const target=path.join(root,'aim-local/character-voice.mjs');
  const server=fs.readFileSync(path.join(root,'aim-local/server.mjs'),'utf8');
  if(!/\bCharacterVoice\.ATTENTIVE_REPLY_INSTRUCTION\b/.test(server)) throw Error('The installed helper does not use this voice module. No files changed.');
  const original=fs.readFileSync(target),before=original.toString('utf8'),after=patchVoice(before);
  if(before===after){console.log('Done. Abby and Mercer already have the direct-reaction rule.');return {alreadyApplied:true};}
  const check=spawnSync(process.execPath,['--input-type=module','--check'],{input:after,encoding:'utf8',windowsHide:true});
  if(check.error||check.status!==0) throw Error('The updated voice module failed its syntax check. No files changed.');
  const parent=path.join(root,'_migration-backups');fs.mkdirSync(parent,{recursive:true});
  const backup=fs.mkdtempSync(path.join(parent,'aim-direct-reactions-'));
  fs.writeFileSync(path.join(backup,'character-voice.mjs'),original);
  const temporary=target+'.direct-reactions.tmp';
  try {fs.writeFileSync(temporary,after,'utf8');fs.renameSync(temporary,target);}
  catch(error){fs.writeFileSync(target,original);throw Error('The update stopped; the original voice file was restored. '+error.message);}
  finally {fs.rmSync(temporary,{force:true});}
  console.log('Done. Restart Start AIM.cmd, then continue chatting.');
  console.log('Only the shared voice rule changed. Backup: '+backup);
  return {alreadyApplied:false,backup};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)) {
  try {install(path.resolve(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'..')));}
  catch(error){console.error(error.message);process.exitCode=1;}
}
