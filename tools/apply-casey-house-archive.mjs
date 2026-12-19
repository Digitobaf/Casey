/* Independent selective updates; each keeps actual installed code backups. */
import path from 'node:path';import{fileURLToPath}from'node:url';
import{install as fixHouse}from'./gratitude-farm/fix-house-return.mjs';
import{install as archiveCrystal}from'./retire-crystal-ball.mjs';
const root=path.resolve(process.argv[2]||path.join(path.dirname(fileURLToPath(import.meta.url)),'..'));
try{console.log('Farmhouse:',JSON.stringify(fixHouse(root)));console.log('Crystal Ball:',JSON.stringify(archiveCrystal(root)));console.log('Done. Press Ctrl+F5 in Casey. The farmhouse returns to the hot spring; Crystal Ball is archived and removed.');}catch(e){console.error(e.message);process.exitCode=1;}
