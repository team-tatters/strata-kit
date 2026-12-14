// The docs' six languages (DEC-2026-12-08-04), in one place for the site config, scripts/sync-docs.mjs and the link
// rewrite. English is the default and sits at the root (/docs/); every other language sits under its code
// (/ko/docs/, /ja/docs/, …). In the public projection the pages are docs/ (English) and docs/<code>/ (the others).
// Korean is the source; Japanese, Chinese, Spanish and French pages exist only where a current translation was
// published, and Starlight shows the English page with a 'not translated yet' notice everywhere else.
export const DOC_LOCALES = [
  { code: 'en', root: true, label: 'English', lang: 'en' },
  { code: 'ko', label: '한국어', lang: 'ko' },
  { code: 'ja', label: '日本語', lang: 'ja' },
  { code: 'zh', label: '简体中文', lang: 'zh-Hans' },
  { code: 'es', label: 'Español', lang: 'es' },
  { code: 'fr', label: 'Français', lang: 'fr' },
];

/** The language codes that sit under their own folder (every one but English). */
export const PREFIXED = DOC_LOCALES.filter((l) => !l.root).map((l) => l.code);
