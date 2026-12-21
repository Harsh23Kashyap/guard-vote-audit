# website

Static study site (Vite 7, TypeScript, no framework).

- `npm ci`, then `npm run build` (writes public/data.json from results/ with build/project_data.py, draws public/share.png with build/og_card.py, then builds dist/).
- `npm run check`: build/check_projection.py compares data.json with the result files.
- `npm run preview`: serves dist/ on 127.0.0.1.
- `SITE_BASE` sets the base path (default `./`); `SITE_URL` (absolute, ending in /) makes og:image, canonical and sitemap absolute.
- tools/check_export.py <record.json>: checks an audit record downloaded from the site against the sealed run (and, for a WorkBench record, its IR by task success against results/amendment-3/amendment3.json).
- UI-SPEC.md, TASTE_REVIEW.md and UNSLOP_REVIEW.md record the design decisions and checks.
