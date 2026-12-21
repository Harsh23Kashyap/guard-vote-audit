# Third-party notices

## Data and code this study reads

- ProvenanceGuard code, github.com/cmu-soda/ProvenanceGuard at commit 3ad7141, Apache License 2.0. Read and run for scoring; no file from it is copied into this package.
- Per-trace results and labels, Zenodo record 21848587, Creative Commons Attribution 4.0. Read from the shared cache; the website shows values computed from these files, credited on the page.

## Shipped with the website (website/dist)

- Newsreader (Production Type), SIL Open Font License 1.1, through the npm package @fontsource-variable/newsreader 5.3.1. Licence checked in the Google Fonts metadata (ofl/newsreader, licence OFL) on 2026-12-09.
- Red Hat Text (MCKL), SIL Open Font License 1.1, through @fontsource-variable/red-hat-text 5.3.1. Licence checked in the Google Fonts metadata (ofl/redhattext, licence OFL) on 2026-12-09.
- Lucide icons (download, rotate-ccw, play, pause), lucide-static 1.68.0, ISC licence. The icon paths are inlined in website/index.html.

- The scroll moment on the escalation heading: tasteskill 2.5.1 (github.com/leonxlnx/taste-skill, copied from the vendored kit in the /ui skill), MIT License, Copyright (c) 2026 Leonxlnx. Verbatim files: website/public/assets/moments/moments.js, website/public/assets/moments/lib.js, website/public/assets/moments/letters-assemble/moment.js, website/public/assets/moments/letters-assemble/moment.css and meta.json; the licence text ships beside them as website/public/assets/moments/LICENSE. Full font, Lucide and page-system licence texts are also served in website/public/licenses/.

## Build tools (not shipped)

- Vite 7 (MIT) and TypeScript 5 (Apache License 2.0), dev dependencies in website/package.json.

## Design review method

- The site follows the tasteskill 2.5.1 checklist and finish gate (MIT License, Copyright (c) 2026 Leonxlnx).

- The unslop review in website/UNSLOP_REVIEW.md follows the "unslop" method and its signs and tokens lists by Damir Sokolovsky, licensed under Creative Commons Attribution 4.0. No text from it is shipped on the site.
