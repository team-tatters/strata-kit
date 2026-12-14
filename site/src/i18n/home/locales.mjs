// The home page's six languages. `docs` is where that language's docs start (DEC-2026-12-08-04): every language has
// its own docs address, and a page not translated yet shows the English page there with a notice.
import en from './en.json';
import ko from './ko.json';
import ja from './ja.json';
import zh from './zh.json';
import es from './es.json';
import fr from './fr.json';

export const LOCALES = [
  { code: 'en', lang: 'en', label: 'English', path: '/', docs: '/docs/', copy: en },
  { code: 'ko', lang: 'ko', label: '한국어', path: '/ko/', docs: '/ko/docs/', copy: ko },
  { code: 'ja', lang: 'ja', label: '日本語', path: '/ja/', docs: '/ja/docs/', copy: ja },
  { code: 'zh', lang: 'zh-CN', label: '简体中文', path: '/zh/', docs: '/zh/docs/', copy: zh },
  { code: 'es', lang: 'es', label: 'Español', path: '/es/', docs: '/es/docs/', copy: es },
  { code: 'fr', lang: 'fr', label: 'Français', path: '/fr/', docs: '/fr/docs/', copy: fr },
];

export const localeOf = (code) => {
  const found = LOCALES.find((l) => l.code === code);
  if (!found) throw new Error(`unknown home locale: ${code}`);
  return found;
};
