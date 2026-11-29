import test from 'node:test';
import assert from 'node:assert/strict';
import { PassThrough } from 'node:stream';

import { createHistoricalBridge, historicalHttpStatus } from './historical.mjs';
import { boundedBody, createReadingBridge, readingStatus } from './reading-api.mjs';

test('historical bridge rejects unknown operations and NUL bytes with invalid_query', async () => {
  const bridge = createHistoricalBridge(process.cwd(), { workspace: '/nonexistent' });
  const badOp = await bridge('drop_tables', {});
  assert.equal(badOp.error, 'invalid_query');
  assert.equal(historicalHttpStatus(badOp), 400);

  const nulQuery = await bridge('lookup', { q: 'Luma\0test' });
  assert.equal(nulQuery.error, 'invalid_query');
  assert.equal(historicalHttpStatus(nulQuery), 400);
});

test('reading bridge fails closed on save without bankRoot and boundedBody rejects oversized streams early', async () => {
  const bridge = createReadingBridge(process.cwd(), { writable: true });
  const saveResult = await bridge('save', '{}');
  assert.equal(saveResult.error, 'reading_unavailable');
  assert.equal(readingStatus(saveResult), 503);

  const viewResult = await bridge('view');
  assert.equal(viewResult.enabled, false);
  assert.equal(readingStatus(viewResult), 200);

  const stream = new PassThrough();
  stream.setTimeout = () => {};
  let destroyed = false;
  const originalDestroy = stream.destroy.bind(stream);
  stream.destroy = (...args) => {
    destroyed = true;
    return originalDestroy(...args);
  };
  const pending = boundedBody(stream, 10);
  stream.write('12345678901');
  assert.equal(await pending, null);
  assert.equal(destroyed, true);
});
