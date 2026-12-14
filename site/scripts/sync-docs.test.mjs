import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { DEV_LAYOUT_MESSAGE, syncDocs } from './sync-docs.mjs';

function tree(files) {
  const root = mkdtempSync(path.join(tmpdir(), 'sync-docs-'));
  for (const f of files) {
    mkdirSync(path.dirname(path.join(root, 'docs', f)), { recursive: true });
    writeFileSync(path.join(root, 'docs', f), '# t\n');
  }
  return root;
}

test('the public layout: English pages go under docs/, Korean pages under ko/docs/', () => {
  const root = tree(['index.md', 'concepts/overview.md', 'images/a.svg', 'ko/index.md', 'ko/concepts/overview.md']);
  try {
    const content = path.join(root, 'content');
    syncDocs(path.join(root, 'docs'), content);
    for (const f of ['docs/index.md', 'docs/concepts/overview.md', 'docs/images/a.svg', 'ko/docs/index.md', 'ko/docs/concepts/overview.md']) {
      assert.ok(existsSync(path.join(content, f)), f);
    }
    assert.ok(!existsSync(path.join(content, 'docs/ko')), 'no Korean pages left under the English folder');
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('six languages: English at docs/, ko, ja, zh, es and fr each under <code>/docs/', () => {
  const codes = ['ko', 'ja', 'zh', 'es', 'fr'];
  const root = tree(['index.md', 'concepts/overview.md', ...codes.flatMap((c) => [`${c}/index.md`, `${c}/images/a.svg`])]);
  try {
    const content = path.join(root, 'content');
    const placed = syncDocs(path.join(root, 'docs'), content);
    assert.deepEqual(Object.keys(placed).sort(), ['en', ...codes].sort());
    for (const c of codes) {
      assert.ok(existsSync(path.join(content, c, 'docs/index.md')), `${c} page`);
      assert.ok(existsSync(path.join(content, c, 'docs/images/a.svg')), `${c} image`);
      assert.ok(!existsSync(path.join(content, 'docs', c)), `no ${c} pages left under the English folder`);
    }
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('a language with no published page yet gets no folder (Starlight falls back to English)', () => {
  const root = tree(['index.md', 'ko/index.md']);
  try {
    const content = path.join(root, 'content');
    assert.deepEqual(Object.keys(syncDocs(path.join(root, 'docs'), content)).sort(), ['en', 'ko']);
    assert.ok(!existsSync(path.join(content, 'ja')));
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('the development layout (en/, ko/, WRITING.md) stops with a pointer to the projection preview', () => {
  const root = tree(['WRITING.md', 'en/index.md', 'ko/index.md', 'ko/faq.md']);
  try {
    const content = path.join(root, 'content');
    assert.throws(() => syncDocs(path.join(root, 'docs'), content), { message: DEV_LAYOUT_MESSAGE });
    assert.match(DEV_LAYOUT_MESSAGE, /project_public\.py preview/);
    assert.ok(!existsSync(content), 'nothing was copied');
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('a missing docs folder is reported', () => {
  assert.throws(() => syncDocs('/nonexistent/docs', '/nonexistent/content'), /does not exist/);
});

test('describe takes the first paragraph as plain text and cuts it at a word', async () => {
  const { describe } = await import('./sync-docs.mjs');
  const md = '---\ntitle: T\n---\n\n# Heading\n\n> a note\n\nThe kit keeps [rules](x.md) as `data` and **files**.\n\nSecond.';
  assert.equal(describe(md), 'The kit keeps rules as data and files.');
  const long = '---\ntitle: T\n---\n\n' + 'word '.repeat(60);
  const d = describe(long);
  assert.ok(d.length <= 155 && d.endsWith('…'), d);
  assert.equal(describe('---\ntitle: T\n---\n\n# Only a heading\n'), '');
});
