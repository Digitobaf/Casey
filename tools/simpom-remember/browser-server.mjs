/* Test-only: run the actual Casey server with a stub chat responder, never a real key/profile. */
import http from 'node:http';import path from 'node:path';import {pathToFileURL} from 'node:url';import {randomBytes} from 'node:crypto';
const root=path.resolve(process.argv[2]),{createAIMServer}=await import(pathToFileURL(path.join(root,'aim-local/server.mjs')));let port=Number(process.argv[3]);
if(!port){const probe=http.createServer();await new Promise(r=>probe.listen(0,'127.0.0.1',r));port=probe.address().port;await new Promise(r=>probe.close(r));}
const server=createAIMServer({token:randomBytes(32).toString('hex'),htmlPath:path.join(root,'Caseys-Room-with-Mood-Ring.html'),port,responder:async()=>'(test fixture)',typingDelay:()=>0});server.listen(port,'127.0.0.1',()=>console.log(port));
