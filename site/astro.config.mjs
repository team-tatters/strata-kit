// @ts-check
// The strata-kit site at strata.tatters.io (DEC-2026-12-14-01, the address of DEC-2026-12-07-01). The home page comes first, in six languages, as Astro
// pages in src/pages (/, /ko/, /ja/, /zh/, /es/, /fr/; the words are in src/i18n/home/). The docs sit below it in the
// same six languages (DEC-2026-12-08-04): /docs/ in English and /<code>/docs/ for the others. They are the Markdown
// in ../docs and ../docs/<code>, which scripts/sync-docs.mjs copies into src/content/docs before every build, so the
// same files read correctly on the GitHub repository page and on this site. Korean is the source and English is
// always there; a Japanese, Chinese, Spanish or French page is published only while its translation matches the
// Korean source, and where it is missing Starlight serves the English page with its 'not translated yet' notice.
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import { unified } from '@astrojs/markdown-remark';
import starlightLinksValidator from 'starlight-links-validator';
import { fileURLToPath } from 'node:url';
import remarkDocLinks from './src/plugins/remark-doc-links.mjs';
import { REPO, SITE } from './src/site.config.mjs';
import { DOC_LOCALES } from './src/i18n/docs-locales.mjs';

const BASE = '/';
const CONTENT = fileURLToPath(new URL('./src/content/docs', import.meta.url));

const locales = Object.fromEntries(DOC_LOCALES.map((l) => [l.root ? 'root' : l.code, { label: l.label, lang: l.lang }]));

/** Sidebar labels per language, keyed by the locales' lang (English is the label itself). */
const LABELS = {
  'Getting started': { ko: '시작하기', ja: 'はじめに', 'zh-Hans': '入门', es: 'Primeros pasos', fr: 'Premiers pas' },
  Tour: { ko: '투어', ja: 'ツアー', 'zh-Hans': '教程', es: 'Recorrido', fr: 'Visite guidée' },
  'Common course — shop-docs': { ko: '공통 코스 — shop-docs', ja: '共通コース — shop-docs', 'zh-Hans': '通用课程 — shop-docs', es: 'Curso común — shop-docs', fr: 'Parcours commun — shop-docs' },
  'Web course — shop-web': { ko: '웹 코스 — shop-web', ja: 'Web コース — shop-web', 'zh-Hans': 'Web 课程 — shop-web', es: 'Curso web — shop-web', fr: 'Parcours web — shop-web' },
  'API course — shop-api': { ko: 'API 코스 — shop-api', ja: 'API コース — shop-api', 'zh-Hans': 'API 课程 — shop-api', es: 'Curso de API — shop-api', fr: 'Parcours API — shop-api' },
  Concepts: { ko: '개념', ja: '概念', 'zh-Hans': '概念', es: 'Conceptos', fr: 'Concepts' },
  Guides: { ko: '방법', ja: 'ガイド', 'zh-Hans': '指南', es: 'Guías', fr: 'Guides' },
  Reference: { ko: '참조', ja: 'リファレンス', 'zh-Hans': '参考', es: 'Referencia', fr: 'Référence' },
};

/** A sidebar group per folder; Starlight fills it from the same folder in each locale (or the English one). */
const group = (label, directory) => ({ label, translations: LABELS[label], items: [{ autogenerate: { directory: `docs/${directory}` } }] });

export default defineConfig({
  site: SITE,
  base: BASE,
  markdown: {
    // Astro 7's default processor runs no remark plugins; the link rewrite needs the unified one.
    processor: unified({ remarkPlugins: [[remarkDocLinks, { contentDir: CONTENT, base: BASE, repo: REPO }]] }),
  },
  integrations: [
    starlight({
      title: 'strata-kit',
      // The title links to the language's home page (/ or /ko/), which is the site's first screen.
      logo: { light: './src/assets/strata-kit-symbol.svg', dark: './src/assets/strata-kit-symbol-dark.svg' },
      defaultLocale: 'root',
      locales,
      social: [{ icon: 'github', label: 'GitHub', href: REPO }],
      // On a page a language has not translated, Starlight shows the English body; this keeps its links in the
      // reader's language (/<code>/docs/…) instead of sending them to the English pages.
      components: { MarkdownContent: './src/components/docs/MarkdownContent.astro' },
      lastUpdated: true,
      customCss: [
        'pretendard/dist/web/variable/pretendardvariable-dynamic-subset.css',
        './src/styles/theme.css',
      ],
      sidebar: [
        group('Getting started', 'getting-started'),
        {
          label: 'Tour', translations: LABELS.Tour,
          items: [
            group('Common course — shop-docs', 'tour/common'),
            group('Web course — shop-web', 'tour/web'),
            group('API course — shop-api', 'tour/api'),
          ],
        },
        group('Concepts', 'concepts'),
        group('Guides', 'guides'),
        group('Reference', 'reference'),
        // faq.md and glossary.md sit at the top of docs/ and are reached from the index page. A sidebar entry by slug
        // fails the build while a page exists in only one language, so they join the sidebar once both are ready.
      ],
      // A link to a page a language has not translated yet reaches Starlight's English fallback there, which is
      // intended, so links to fallback pages are not errors.
      plugins: [starlightLinksValidator({ errorOnFallbackPages: false })],
    }),
  ],
});
