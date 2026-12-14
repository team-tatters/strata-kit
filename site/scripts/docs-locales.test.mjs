// The docs' languages match the home page's six, and each home links to its own language's docs (DEC-2026-12-08-04).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { DOC_LOCALES, PREFIXED } from '../src/i18n/docs-locales.mjs';

test('the docs have the home page\'s six languages, English at the root and zh as zh-Hans', () => {
  assert.deepEqual(DOC_LOCALES.map((l) => l.code), ['en', 'ko', 'ja', 'zh', 'es', 'fr']);
  assert.deepEqual(PREFIXED, ['ko', 'ja', 'zh', 'es', 'fr']);
  assert.equal(DOC_LOCALES.find((l) => l.code === 'zh').lang, 'zh-Hans');
  assert.equal(DOC_LOCALES.filter((l) => l.root).length, 1);
});
