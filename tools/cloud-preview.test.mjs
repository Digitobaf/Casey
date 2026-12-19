import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, mkdir, writeFile, rm } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { createCloudPreview } from './cloud-preview.mjs';

test('Cloud preview preserves app bytes, serves public assets and excludes private routes', async () => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'casey-cloud-preview-'));
  const htmlPath = path.join(root, 'Caseys-Room-with-Mood-Ring.html');
  const html = '<!doctype html><html><head><meta charset="utf-8"></head><body>Café</body></html>';
  await mkdir(path.join(root, 'assets'));
  await writeFile(htmlPath, html);
  await writeFile(path.join(root, 'assets', 'sample.css'), 'body{color:#123}');
  await writeFile(path.join(root, '.env'), 'PRIVATE_FIXTURE=never-served');
  const server = createCloudPreview({ htmlPath });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const base = `http://127.0.0.1:${server.address().port}`;
  try {
    const page = await fetch(base + '/');
    assert.equal(page.status, 200);
    assert.equal(await page.text(), html);
    assert.equal(page.headers.get('Cache-Control'), 'no-store');
    assert.equal((await fetch(base + '/?review=1')).status, 200);
    const head = await fetch(base + '/', { method: 'HEAD' });
    assert.equal(Number(head.headers.get('Content-Length')), Buffer.byteLength(html));
    assert.equal(await head.text(), '');
    const asset = await fetch(base + '/assets/sample.css', { headers: { Range: 'bytes=0-3' } });
    assert.equal(asset.status, 206);
    assert.equal(await asset.text(), 'body');
    for (const route of ['/.env', '/aim-local/server.mjs', '/package.json', '/_migration-backups/file']) {
      assert.equal((await fetch(base + route)).status, 404, route);
    }
    assert.equal((await fetch(base + '/', { method: 'POST' })).status, 405);
    const api = await fetch(base + '/api/health');
    assert.equal(api.status, 503);
    assert.equal((await api.json()).error.code, 'LOCAL_AIM_REQUIRED');
  } finally {
    server.closeAllConnections();
    await new Promise(resolve => server.close(resolve));
    await rm(root, { recursive: true, force: true });
  }
});
