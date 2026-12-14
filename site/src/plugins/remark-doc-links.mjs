// Drops the leading "# Title" and rewrites the relative links the docs are written with, so one Markdown file works on GitHub and on this site.
//   ../concepts/overview.md#why  ->  /docs/concepts/overview/#why        (an English page)
//   concepts/overview.md in ko/  ->  /ko/docs/concepts/overview/         (a Korean page; ja, zh, es, fr alike)
//   ../../CONTRIBUTING.md        ->  https://github.com/<repo>/blob/main/CONTRIBUTING.md   (a file outside docs/)
//   ../../core/docs/ko/          ->  https://github.com/<repo>/tree/main/core/docs/ko/
// scripts/sync-docs.mjs puts the repository's docs/ at src/content/docs/docs and docs/<code> (ko, ja, zh, es, fr) at
// src/content/docs/<code>/docs. A link is resolved where the page lives in the repository, then turned into a site
// address or a repository address. A page in docs/<code>/ is one folder deeper than an English page, so its links
// out of docs/ carry one more ../ (public/docs/WRITING.md); a link to a page the language does not have yet still
// gets the language's address, where Starlight shows the English page with a notice.
import path from 'node:path';
import { PREFIXED } from '../i18n/docs-locales.mjs';

const EXTERNAL = /^([a-z][a-z0-9+.-]*:|\/|#)/i;

/** The page's path in the repository (docs/…, docs/<code>/…) from its path under the content folder, or null. */
function repoPathOf(rel) {
  for (const code of PREFIXED) {
    if (rel.startsWith(`${code}/docs/`)) return `docs/${code}/${rel.slice(`${code}/docs/`.length)}`;
  }
  if (rel.startsWith('docs/')) return rel;
  return null;
}

/** The site address of a repository page under docs/ (language first: /docs/…, /ko/docs/…, /ja/docs/…). */
function siteSlugOf(repoPath) {
  const code = PREFIXED.find((c) => repoPath.startsWith(`docs/${c}/`));
  let page = repoPath.slice(code ? `docs/${code}/`.length : 'docs/'.length).replace(/\.mdx?$/, '').toLowerCase();
  if (page === 'index') page = '';
  else if (page.endsWith('/index')) page = page.slice(0, -'/index'.length);
  return `${code ? `${code}/docs` : 'docs'}${page ? `/${page}` : ''}`;
}

/** Pure: the new URL for `url` written in the page at `file`, or null to leave it. */
export function rewrite(url, file, { contentDir, base, repo }) {
  if (!url || EXTERNAL.test(url)) return null;
  const from = repoPathOf(path.relative(contentDir, file).split(path.sep).join('/'));
  if (!from) return null;
  const [target, hash = ''] = url.split(/(?=#)/);
  const trailing = target.endsWith('/');
  const resolved = path.posix.normalize(path.posix.join(path.posix.dirname(from), target));
  if (resolved.startsWith('..')) return null;
  if (resolved.startsWith('docs/')) {
    if (!/\.mdx?$/.test(resolved)) return null; // images and other files beside the pages
    return `${base.replace(/\/$/, '')}/${siteSlugOf(resolved)}/${hash}`;
  }
  return `${repo}/${trailing ? 'tree' : 'blob'}/main/${resolved}${trailing && !resolved.endsWith('/') ? '/' : ''}${hash}`;
}

export default function remarkDocLinks(options) {
  return (tree, vfile) => {
    // The pages open with "# Title" for the GitHub view; the site draws the frontmatter title, so drop the copy.
    const first = tree.children?.[0];
    if (first?.type === 'heading' && first.depth === 1) tree.children.shift();
    const file = vfile.path ?? vfile.history?.[0];
    if (!file) return;
    const walk = (node) => {
      if (node.type === 'link' || node.type === 'definition') {
        const next = rewrite(node.url, file, options);
        if (next) node.url = next;
      }
      for (const child of node.children ?? []) walk(child);
    };
    walk(tree);
  };
}
