import { test } from 'node:test';
import assert from 'node:assert/strict';
import { rewrite } from '../src/plugins/remark-doc-links.mjs';

// The content folder as scripts/sync-docs.mjs lays it out: English pages under docs/, Korean pages under ko/docs/.
const opts = { contentDir: '/s/src/content/docs', base: '/', repo: 'https://github.com/example/shop-docs' };
const ko = '/s/src/content/docs/ko/docs/index.md';
const en = '/s/src/content/docs/docs/index.md';

test('a page link becomes the page address, language first, keeping the anchor', () => {
  assert.equal(rewrite('concepts/overview.md', ko, opts), '/ko/docs/concepts/overview/');
  assert.equal(rewrite('../concepts/overview.md#why', '/s/src/content/docs/docs/guides/a.md', opts), '/docs/concepts/overview/#why');
  assert.equal(rewrite('getting-started/01-install.md', en, opts), '/docs/getting-started/01-install/');
  assert.equal(rewrite('../tour/common/01-install.md', '/s/src/content/docs/ko/docs/guides/a.md', opts), '/ko/docs/tour/common/01-install/');
});

test('an index page becomes its folder', () => {
  assert.equal(rewrite('index.md', '/s/src/content/docs/ko/docs/faq.md', opts), '/ko/docs/');
  assert.equal(rewrite('../index.md', '/s/src/content/docs/ko/docs/faq.md', opts), '/docs/');
  assert.equal(rewrite('index.md', '/s/src/content/docs/docs/faq.md', opts), '/docs/');
});

test('a base other than / is kept in front', () => {
  assert.equal(rewrite('faq.md', en, { ...opts, base: '/kit/' }), '/kit/docs/faq/');
});

test('a file outside docs becomes its GitHub address', () => {
  assert.equal(rewrite('../../CONTRIBUTING.md', ko, opts), 'https://github.com/example/shop-docs/blob/main/CONTRIBUTING.md');
  assert.equal(rewrite('../CONTRIBUTING.md', en, opts), 'https://github.com/example/shop-docs/blob/main/CONTRIBUTING.md');
  assert.equal(rewrite('../../core/docs/ko/', ko, opts), 'https://github.com/example/shop-docs/tree/main/core/docs/ko/');
  assert.equal(rewrite('../core/docs/en/', en, opts), 'https://github.com/example/shop-docs/tree/main/core/docs/en/');
});

test('every language resolves its links to its own docs address', () => {
  for (const code of ['ko', 'ja', 'zh', 'es', 'fr']) {
    const page = `/s/src/content/docs/${code}/docs/guides/a.md`;
    assert.equal(rewrite('../concepts/overview.md#anchor', page, opts), `/${code}/docs/concepts/overview/#anchor`, code);
    assert.equal(rewrite('../index.md', page, opts), `/${code}/docs/`, code);
  }
});

test('links out of docs carry one more ../ outside English, and anchors are kept as written per language', () => {
  const ja = '/s/src/content/docs/ja/docs/index.md';
  const fr = '/s/src/content/docs/fr/docs/guides/a.md';
  assert.equal(rewrite('../../CONTRIBUTING.md', ja, opts), 'https://github.com/example/shop-docs/blob/main/CONTRIBUTING.md');
  assert.equal(rewrite('../../../CONTRIBUTING.md', fr, opts), 'https://github.com/example/shop-docs/blob/main/CONTRIBUTING.md');
  assert.equal(rewrite('../../core/docs/ja/', ja, opts), 'https://github.com/example/shop-docs/tree/main/core/docs/ja/');
  assert.equal(rewrite('faq.md#参照', ja, opts), '/ja/docs/faq/#参照');
  assert.equal(rewrite('faq.md#référence', '/s/src/content/docs/fr/docs/index.md', opts), '/fr/docs/faq/#référence');
  // the English depth from a Japanese page lands one level short, inside docs/: not a GitHub link
  assert.notEqual(rewrite('../CONTRIBUTING.md', ja, opts), 'https://github.com/example/shop-docs/blob/main/CONTRIBUTING.md');
});

test('a folder that is not a docs language is not treated as one', () => {
  assert.equal(rewrite('faq.md', '/s/src/content/docs/de/docs/index.md', opts), null);
});

test('external links, anchors, images and paths above the repository are left alone', () => {
  for (const url of ['https://example.com', '#참조', '/abs', 'mailto:a@b.c', 'images/strata-loop-ko.svg', '../../../x.md']) {
    assert.equal(rewrite(url, ko, opts), null, url);
  }
});

test('the leading # title is dropped, since the site already shows the page title', async () => {
  const { default: plugin } = await import('../src/plugins/remark-doc-links.mjs');
  const tree = { type: 'root', children: [
    { type: 'heading', depth: 1, children: [{ type: 'text', value: 'T' }] },
    { type: 'paragraph', children: [{ type: 'link', url: 'faq.md', children: [] }] },
    { type: 'heading', depth: 1, children: [{ type: 'text', value: 'later' }] },
  ] };
  plugin(opts)(tree, { path: ko });
  assert.deepEqual(tree.children.map((n) => n.type), ['paragraph', 'heading']);
  assert.equal(tree.children[0].children[0].url, '/ko/docs/faq/');
});
