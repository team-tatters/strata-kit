// Copies the repository's docs/ (English pages at the top, the other languages under ko/, ja/, zh/, es/, fr/) into
// src/content/docs, replacing what was there. The copy is a build input only: it is ignored by git, and the pages are edited in docs/.
//
// The site's addresses put the language first, so a language's home page and its docs share one prefix:
//   docs/<page>.md     ->  src/content/docs/docs/<page>.md      ->  /docs/<page>/
//   docs/ko/<page>.md  ->  src/content/docs/ko/docs/<page>.md   ->  /ko/docs/<page>/
//   docs/ja/<page>.md  ->  src/content/docs/ja/docs/<page>.md   ->  /ja/docs/<page>/   (zh, es, fr alike)
// A Japanese, Chinese, Spanish or French page that is not there (not translated, or its translation fell behind the
// Korean source) is filled by Starlight with the English page and a notice (DEC-2026-12-08-04).
// Starlight reads the language from the first segment of the address, so /docs/ko/ is not possible without losing
// its language switcher. The home pages (/, /ko/, /ja/, /zh/, /es/, /fr/) are Astro pages in src/pages, not content.
//
// That layout is the public projection's. In the development repository the folder next to site/ is public/docs,
// laid out for writing (en/, ko/, WRITING.md) with draft pages that only the projection pairs up, so the site is
// built from a projection there: tools/project_public.py preview --out DIR, then build in DIR/site.
import { cpSync, existsSync, mkdirSync, renameSync, rmSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { PREFIXED } from '../src/i18n/docs-locales.mjs';

export const DEV_LAYOUT_MESSAGE =
  'sync-docs: this is the development layout of the docs (docs/en, docs/ko, WRITING.md), not the public one. ' +
  'Build the site from a projection: python3 tools/project_public.py preview --out DIR, then pnpm build in DIR/site.';

/** Copies `from` (the public docs/ folder) into `content` (src/content/docs) and returns the folder per language
 * ({ en, ko, ja, … } for the languages present). Throws on the development layout. */
export function syncDocs(from, content) {
  if (!existsSync(from)) {
    throw new Error(`sync-docs: ${from} does not exist. The site is built from a public projection, where docs/ sits next to site/.`);
  }
  if (existsSync(`${from}/en`) || existsSync(`${from}/WRITING.md`)) throw new Error(DEV_LAYOUT_MESSAGE);
  const en = `${content}/docs`;
  rmSync(content, { recursive: true, force: true });
  cpSync(from, en, { recursive: true });
  const placed = { en };
  for (const code of PREFIXED) {
    if (!existsSync(`${en}/${code}`)) continue;
    mkdirSync(`${content}/${code}`, { recursive: true });
    renameSync(`${en}/${code}`, `${content}/${code}/docs`);
    placed[code] = `${content}/${code}/docs`;
  }
  return placed;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const from = fileURLToPath(new URL('../../docs', import.meta.url));
  const content = fileURLToPath(new URL('../src/content/docs', import.meta.url));
  try {
    const placed = syncDocs(from, content);
    console.log(`sync-docs: copied ${from} -> ${content} (${Object.keys(placed).join(', ')})`);
  } catch (e) {
    console.error(e.message);
    process.exit(1);
  }
}
