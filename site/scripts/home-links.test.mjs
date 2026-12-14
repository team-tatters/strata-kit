// Every link on the built home pages that points into this site must reach a built page or file. The docs are
// Markdown that may not be published yet (a page reaches the public projection only when it is ready), so a home
// link can name a page the build never made; starlight-links-validator checks the docs only, not these pages.
// It reads dist/, so run it after `pnpm build` (`pnpm check:home`); without a build it is skipped.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const dist = process.env.SITE_DIST ?? fileURLToPath(new URL('../dist', import.meta.url));
const homes = ['', 'ko', 'ja', 'zh', 'es', 'fr'];

/** The built file a site path is served from, or null. */
export function builtFile(root, href) {
  const clean = decodeURI(href.split(/[?#]/)[0]);
  const candidates = clean.endsWith('/') ? [path.join(root, clean, 'index.html')]
    : [path.join(root, clean), path.join(root, clean, 'index.html'), path.join(root, `${clean}.html`)];
  return candidates.find((p) => existsSync(p)) ?? null;
}

test('the home pages link only to pages and files the build made', { skip: !existsSync(path.join(dist, 'index.html')) && `no build at ${dist}` }, () => {
  const missing = [];
  let checked = 0;
  for (const home of homes) {
    const page = path.join(dist, home, 'index.html');
    assert.ok(existsSync(page), `home page ${home || 'en'} was built`);
    const html = readFileSync(page, 'utf8');
    for (const [, href] of html.matchAll(/\s(?:href|src)="(\/[^"/][^"]*|\/)"/g)) {
      checked += 1;
      if (!builtFile(dist, href)) missing.push(`/${home}${home ? '/' : ''} -> ${href}`);
    }
  }
  assert.ok(checked > 0, 'found links to check');
  assert.deepEqual(missing, [], `links to pages the build did not make:\n${missing.join('\n')}`);
});
