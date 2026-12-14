# Home page copy

Every word on the home page (`/`, `/ko/`, `/ja/`, `/zh/`, `/es/`, `/fr/`) lives in one file per language:
`src/i18n/home/{en,ko,ja,zh,es,fr}.json`. The files have the same keys; change a sentence in all six when its
meaning changes. The page itself is `src/components/home/Home.astro` (with `Strata.astro` for the hero drawing and
`LanguageMenu.astro`); styles are `src/styles/home.css`. Addresses (site, repository, install command, tatters.io,
Quilt) are not copy and live in `src/site.config.mjs`. Profile ids and their status are data in `Home.astro`.

The docs are in six languages, with Korean as the original. `footer.docsNote` says so in every language.

## Where each string appears

| Key | Where on the page |
|---|---|
| `meta.title`, `meta.description` | browser tab, search results and link previews (`<title>`, description, Open Graph) |
| `nav.skip` | the "skip to content" link that appears on the first Tab press |
| `nav.home` | screen-reader name of the logo link, top left |
| `nav.docs`, `nav.tour`, `nav.github` | top bar links (Tour is hidden on narrow screens); `docs` and `github` repeat in the footer |
| `nav.language` | screen-reader name of the language menu, top right |
| `hero.title` | the large headline (the page's only `h1`). In ja and zh a `\|` marks where the line may break; each phrase between them stays on one line |
| `hero.lede` | the paragraph under the headline |
| `hero.runsOn` | the smaller line under it, naming the agents it runs on |
| `hero.primary`, `hero.secondary` | the two buttons: to the docs, to the GitHub repository |
| `strata.vault` | the tab on top of the layer drawing |
| `strata.index` / `indexNote`, `strata.living` / `livingNote`, `strata.worklog` / `worklogNote` | the three layers of the drawing, top to bottom, name and note |
| `strata.fault` | the clay label above the stitched fault line |
| `strata.tagline` | bold line under the drawing (kept in English in every language, as in the READMEs) |
| `strata.label` | the sentence under it explaining the drawing |
| `install.heading`, `install.body` | left side of the dark install band |
| `install.copy`, `install.copyLabel` | the copy button's text and its screen-reader name |
| `install.copied`, `install.copyFailed` | the short message under the command after pressing copy |
| `install.needs`, `install.other` | the line under the command, and its link to the step-by-step install page |
| `install.channelsHeading`, `install.channels[]` (`app`, `how`) | the small list under the install command: where the kit goes in each app |
| `does.heading`, `does.items[].title`, `does.items[].body`, `does.items[].limit` | "Five differences" — five rows, title on the left, text and its honest limit (small) on the right |
| `fit.heading`, `fit.lede`, `fit.items[]` (`title`, `body`), `fit.link`, `fit.limit` | "Fit the rules to you" — three columns (project, yourself, the kit), the link to the customisation page and its limit line |
| `parts.heading`, `parts.lede` | heading and line of the parts section |
| `parts.cards`, `parts.skills`, `parts.roles` (`title`, `body`, `link`) | the three columns; `link` is the text of the link to the concept page |
| `parts.profiles.title`, `body`, `meaning`, `link` | the profiles row, left side |
| `parts.profiles.active`, `draft` | the status pill next to each profile id, right side |
| `compare.heading`, `compare.lede`, `compare.cols[]`, `compare.rows[]` (`label`, `cells[]`), `compare.note` | the comparison table. Other tools are named by kind, never by product name; the last column is strata-kit |
| `effect.heading`, `effect.lede`, `effect.figures[]` (`value`, `label`, `note`), `effect.methodHeading`, `effect.method[]`, `effect.note`, `effect.link` | "Effect, only in numbers counted from records" (DEC-2026-12-09-14): each figure comes from a record (`tools/effect_report.py`) and carries its limit, including unfavourable ones |
| `tour.heading`, `tour.lede` | heading and paragraph of the tour band |
| `tour.colCourse` … `tour.colNeeds` | table headings (on narrow screens, the small label above each value) |
| `tour.courses[]` (`name`, `project`, `learn`, `needs`) | one table row per course: common, web, API — in that order, the links depend on it |
| `tour.start`, `tour.note` | the button under the table and the line beside it |
| `limits.heading`, `limits.items[]` | "Where it stands" — the honest limits, one line each |
| `footer.license`, `footer.docsNote` | under the name in the footer |
| `footer.quilt` | footer link to quilt.tatters.io |
| `footer.by` | footer link to tatters.io, bottom right |

## Sources

The sentences are taken from `public/README*.md` (all six languages — their terms are reused in the translations),
`public/docs/` (index, tour index), `public/install.sh` (what the script does) and the product page on tatters.io,
whose "무엇을 해 주나" headings are reused for `does.items[].title`. The skill count follows the README (16 core
skills; the tatters.io page still says 15).

## Before publishing (draft)

- `hero.title`, `hero.lede`, `strata.*`, `install.heading`, `parts.lede`, `tour.heading`, `limits.heading` are draft
  wording for this page, not taken word for word from a source. (확인 필요)
- `tour.note` says how far the tour is written: the first three lessons of the common course have text, the other
  seven and the web and API courses are outlines. Change it as lessons are written. (확인 필요)
- `strata.tagline` stays English in all six languages, following the READMEs. (확인 필요)
- The ja, zh, es and fr text is a first translation by an agent from the README wording; a native reader should
  check it. (확인 필요)
- The links into the docs only work once those pages are published: today every page under `public/docs` is a
  draft, so a real projection has no `/docs/` pages except the generated reference tables. `pnpm check:home`
  (scripts/home-links.test.mjs, run after a build) lists every home link the build did not make; on a preview
  projection, where drafts stand in, it passes.
