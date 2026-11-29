import test from 'node:test';
import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { promisify } from 'node:util';

import { prepareReadingWorkspace } from './reading-dev.mjs';

test('prepareReadingWorkspace surfaces validation errors when CLI exits non-zero with error JSON', async () => {
  await assert.rejects(
    prepareReadingWorkspace({
      root: process.cwd(),
      bankRoot: '/tmp/existing-demo',
      python: process.execPath,
      workspaceExists: true,
      exec: async () => {
        const error = new Error('Command failed');
        error.code = 2;
        error.stdout = JSON.stringify({ enabled: false, error: 'invalid_bank_state' });
        throw error;
      },
    }),
    /Existing reading workspace failed validation; it has been preserved\./,
  );

  await assert.rejects(
    prepareReadingWorkspace({
      root: process.cwd(),
      bankRoot: '/tmp/missing-demo',
      python: process.execPath,
      workspaceExists: false,
      exec: async () => {
        throw new Error('python executable missing');
      },
    }),
    /python executable missing/,
  );

  const ok = await prepareReadingWorkspace({
    root: process.cwd(),
    bankRoot: '/tmp/valid-demo',
    python: process.execPath,
    workspaceExists: false,
    exec: async () => ({ stdout: JSON.stringify({ enabled: true, passages: [] }), stderr: '' }),
  });
  assert.equal(ok.enabled, true);
});

test('reading-dev CLI requires explicit --synthetic opt-in', async () => {
  const temp = await mkdtemp(path.join(os.tmpdir(), 'jeb-reading-dev-'));
  try {
    await assert.rejects(
      promisify(execFile)(process.execPath, ['web/reading-dev.mjs'], { encoding: 'utf8' }),
      error => error.code === 2 && /Explicit opt-in required/.test(error.stderr),
    );
    const dummy = path.join(temp, 'not-written');
    await writeFile(dummy, 'ok', 'utf8');
  } finally {
    await rm(temp, { recursive: true, force: true });
  }
});
