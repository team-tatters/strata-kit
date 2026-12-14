import { test } from 'node:test';
import assert from 'node:assert/strict';
import { localizeFallbackLinks } from '../src/plugins/fallback-links.mjs';

test('links to the English docs move under the reader language', () => {
  const html = '<p><a href="/docs/concepts/overview/#why">x</a> <a href=\'/docs/faq/\'>y</a> <a href="/docs/">z</a></p>';
  assert.equal(localizeFallbackLinks(html, 'ja'),
    '<p><a href="/ja/docs/concepts/overview/#why">x</a> <a href=\'/ja/docs/faq/\'>y</a> <a href="/ja/docs/">z</a></p>');
});

test('other links stay: anchors, other languages, repository and outside addresses, images', () => {
  const html = '<a href="#a">1</a><a href="/ko/docs/x/">2</a><a href="https://github.com/e/r/blob/main/docs/x.md">3</a>'
    + '<img src="/docs/images/a.png"><a href="/fr/">4</a><a href="/docsearch/">5</a>';
  assert.equal(localizeFallbackLinks(html, 'es'), html);
});

test('no locale (the English page itself) changes nothing; a base other than / is kept', () => {
  const html = '<a href="/docs/x/">x</a>';
  assert.equal(localizeFallbackLinks(html, undefined), html);
  assert.equal(localizeFallbackLinks('<a href="/kit/docs/x/">x</a>', 'zh', '/kit/'), '<a href="/kit/zh/docs/x/">x</a>');
});
