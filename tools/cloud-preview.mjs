/** Read-only Cloud preview; the local AIM helper and launcher stay separate. */
import http from 'node:http';
import { createReadStream } from 'node:fs';
import { stat } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { serveAsset } from '../aim-local/asset-server.mjs';

const projectRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const defaultHtml = path.join(projectRoot, 'Caseys-Room-with-Mood-Ring.html');

export function createCloudPreview({ htmlPath = defaultHtml } = {}) {
  return http.createServer(async (req, res) => {
    try {
      if (await serveAsset(req, res, htmlPath)) return;
      const route = (req.url || '').split('?')[0];
      if (route === '/' || route === '/Caseys-Room-with-Mood-Ring.html') {
        if (!['GET', 'HEAD'].includes(req.method)) {
          res.writeHead(405, { Allow: 'GET, HEAD' });
          res.end();
          return;
        }
        const info = await stat(htmlPath);
        res.writeHead(200, {
          'Content-Type': 'text/html; charset=utf-8',
          'Content-Length': info.size,
          'Cache-Control': 'no-store',
          'X-Content-Type-Options': 'nosniff',
        });
        if (req.method === 'HEAD') return res.end();
        const stream = createReadStream(htmlPath);
        res.once('close', () => stream.destroy());
        stream.once('error', () => res.destroy());
        stream.pipe(res);
        return;
      }
      if (route.startsWith('/api/')) {
        res.writeHead(503, {
          'Content-Type': 'application/json; charset=utf-8',
          'Cache-Control': 'no-store',
        });
        res.end(JSON.stringify({
          connected: false,
          error: { code: 'LOCAL_AIM_REQUIRED', message: 'AIM is available through the local Start AIM launcher.' },
        }));
        return;
      }
      res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
      res.end('Not found.');
    } catch {
      if (!res.headersSent) res.writeHead(500, { 'Content-Type': 'text/plain; charset=utf-8' });
      res.end('Preview unavailable.');
    }
  });
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const port = Number(process.env.CASEY_PREVIEW_PORT ?? 3000);
  const host = process.env.CASEY_PREVIEW_HOST || '0.0.0.0';
  if (!Number.isInteger(port) || port < 0 || port > 65535) throw new Error('Invalid CASEY_PREVIEW_PORT');
  const server = createCloudPreview();
  server.listen(port, host, () => {
    console.log(`Casey's Room preview: http://${host}:${server.address().port}/`);
  });
}
