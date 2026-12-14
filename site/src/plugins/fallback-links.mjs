// On a fallback page (a language without that page's translation, where Starlight shows the English page) the body
// was rendered once from the English Markdown, so its links point at /docs/…. Moving them to /<code>/docs/… keeps the
// reader in their language: a translated page opens in that language, an untranslated one falls back again with the
// same notice. Used by src/components/docs/MarkdownContent.astro, which wraps Starlight's MarkdownContent.

/** Pure: `html` with every href to the English docs (`<base>docs/…`) moved under `<base><locale>/docs/…`. */
export function localizeFallbackLinks(html, locale, base = '/') {
  if (!locale) return html;
  const root = base.endsWith('/') ? base : `${base}/`;
  const from = `${root}docs/`;
  const esc = from.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  return html.replace(new RegExp(`(\\shref=)(["'])${esc}`, 'g'), `$1$2${root}${locale}/docs/`)
    .replace(new RegExp(`(\\shref=)(["'])${root.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}docs(["'#])`, 'g'), `$1$2${root}${locale}/docs$3`);
}
