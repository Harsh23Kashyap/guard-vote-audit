# UI design contract: ProvenanceGuard reproduction study

## Audience and job

Readers: Eunsuk Kang's group and other software engineering and AI safety researchers who know LLM guards and agent benchmarks. The page has one job: show, in two minutes, what the ProvenanceGuard paper measured, that its released numbers reproduce, and what a label-free audit of its 33 guard setups can and cannot see. The one action is to audit a guard setup in the explorer and export the record.

Kind for the finish gate: tech. Category: "ProvenanceGuard reproduction study". Primary action: "Audit a guard setup".

## Design system

| Property | Value |
|---|---|
| Tool | Vite 7 and TypeScript static build, no framework |
| Component library | none; native radio inputs, select and details, styled to the tokens |
| Icon library | Lucide (ISC) through the icon tool: download, rotate-ccw, play, pause, external-link |
| Fonts | Newsreader (display, variable opsz and wght) and Red Hat Text (body and UI), both OFL 1.1, self-hosted through @fontsource-variable |

## Token plan (pass 1)

Color, six named values (light / dark):

| Name | Light | Dark | Role |
|---|---|---|---|
| Paper | #F2F3EF | #12161B | page ground (60%) |
| Sheet | #E6E8E2 | #1C2127 | panels, the explorer surface, the methods band (30%) |
| Graphite | #1B1F24 | #EEF0EC | text, labelled-rate marks, hairlines at 14% |
| Slate | #555C63 | #A1A8AF | muted text, axis labels |
| Carbon navy | #1A2133 | #A3B3D6 | the accent: primary button, focus ring, links, selected controls |
| Ochre | #8A5E10 | #D9B26A | the audit estimate in every chart, and nothing else |

Accent reserved for: the primary button fill, the focus ring, text links, the checked radio and the selected row. Ochre is a data colour, never a button or a ground.

Type: Newsreader at 500 for h1 and h2 (opsz follows size), Red Hat Text 400 and 500 for everything else. Three weights in all (400, 500, and Newsreader 500). Scale 1.25 from 16: 13, 14 (only labels and axis text), 16 body, 20 lead and card titles, 25 h3, 32 h2 on phones, 40 h2 at 1440, 50 h1 on phones scale down to 38, h1 64 at 1440. Body line height 1.6, headings 1.1 to 1.2. Measure at most 62 characters for prose.

Spacing: 8, 16, 24, 32, 48, 64, 96 only. Heading to its content 48 (32 on a phone); cards 24 apart; card padding 24 or 32.

Layout concept: a left-aligned 12-column page on one 1280px wrap, each section one or two screens tall at 1440x900, every split text left on columns 1 to 6 and the visual on 7 to 12, top-aligned; the explorer is the one section that runs the full wrap.

```
+--------------------------------------------------------------------------+
| ProvenanceGuard study    Paper Audit Failure Explorer Methods [Audit a..]|
+--------------------------------------------------------------------------+
| h1 Label-free audit of ProvenanceGuard  |  interval card                 |
|    guard setups (reproduction study)    |  Agent-SafetyBench  |o-|  .05  |
| question line                           |  WorkBench               |-o-| |
| finding, both benchmarks, denominators  |  control row                   |
| control line                            |  saved case: PvGd on WorkBench |
| [Audit a guard setup] [Read the paper]  |                                |
+--------------------------------------------------------------------------+
| h2 What the paper measured | three stages in order | reproduction bars   |
+--------------------------------------------------------------------------+
| h2 The audit, setup by setup: gap ladder, two panels, 33 rows each       |
+--------------------------------------------------------------------------+
| h2 Why WorkBench fails | posterior by trace group | false alarms by method|
+--------------------------------------------------------------------------+
| h2 Explorer: benchmark radios, setup select, compare select | evidence    |
|    panel, comparison panel, export button, checker command               |
+--------------------------------------------------------------------------+
| h2 Escalation thresholds: step through 0.5 to 0.99 | shared misses        |
+--------------------------------------------------------------------------+
| h2 Methods, limits and sources: disclosures                               |
+--------------------------------------------------------------------------+
| footer: close row, links, provenance, the two required lines             |
+--------------------------------------------------------------------------+
```

Alignment: everything starts on the left line or the split line (column 7); nothing is centred.

Signature: the gap ladder. For each of the 33 guard setups (11 backbones x 3 methods) one row joins the error rate the authors' labels give (a graphite dot) to the error rate the label-free audit estimates (an ochre ring). On Agent-SafetyBench the dots and rings sit on top of each other; on WorkBench the 11 ProvenanceGuard rows stretch to the right. The object is the study's own result, drawn from results/sealed-run-1/extension.json, and the same ladder row is the evidence panel in the explorer.

## Critique against the defaults (pass 2)

- Palette. First draft was a cool white ground with a slate-blue accent, the palette tool's own neutral and what any data site gets. Revised: the ground moves to a grey-green paper (#F2F3EF), and the accent became the near-black carbon navy because the design registry already holds every mid-tone accent within CIEDE2000 15 of recent sites; colour now lives in one data hue, ochre, which marks the audit's estimate. That makes the page read as an audit ledger: ink for what the labels say, ochre for what the audit guesses. Not look 1 (no cream, no terracotta), not look 2 (light ground, the ochre is a data mark, not an acid accent).
- Type. First instinct was a grotesk plus a mono for numbers, which is look 5 (mono data labels). Revised: Newsreader headings give the page the voice of a paper; Red Hat Text with tabular figures carries every number, so no monospace labels anywhere.
- Layout. First draft was a centred hero with a big stat and three cards under it, the default hero. Revised: a left split whose visual is the interval card, the finding itself drawn against the 0.05 margin; no stat strip, no card row.
- Signature. A generic bar chart of MAE per benchmark would fit any study. The gap ladder shows each guard setup, so the WorkBench failure on ProvenanceGuard is visible as eleven long rows without reading a number.
- Chrome. No eyebrows, no all-caps labels, no arrow glyph on links, no middle-dot meta, one 1px hairline weight, one radius (8px panels, 6px controls).
- One accessory removed: a background grid pattern behind the ladder was planned and dropped; the ladder's own row rules are enough.

## Spacing scale

| Token | Value | Usage |
|---|---|---|
| s1 | 8px | icon gaps, tight label pairs |
| s2 | 16px | paragraph spacing, control gaps |
| s3 | 24px | card padding, grid gaps |
| s4 | 32px | between blocks inside a section, heading gap on phones |
| s5 | 48px | heading to content |
| s6 | 64px | hero bottom padding, section bottom padding |
| s7 | 96px | section top padding at 1440 |

Exceptions: the fixed nav is 72px tall (48 plus 24), a layout height, not a spacing value.

## Typography

| Role | Size | Weight | Line height |
|---|---|---|---|
| Body | 16px | 400 | 1.6 |
| Label, axis text | 14px (13 for chart ticks) | 500 | 1.3 |
| Lead, card title | 20px | 400 / 500 | 1.5 |
| h3 | 25px | 500 | 1.2 |
| h2 | 40px (32 on a phone) | Newsreader 500 | 1.1 |
| h1 | 64px (38 on a phone) | Newsreader 500 | 1.05 |

## Color (60/30/10)

| Role | Light | Dark | Usage |
|---|---|---|---|
| Dominant | #F2F3EF | #12161B | ground |
| Secondary | #E6E8E2 | #1C2127 | panels |
| Accent | #1A2133 | #A3B3D6 | reserved list above |
| Destructive | none | none | the page has no destructive action |
| On-accent | #F2F3EF | #12161B | primary button label |
| Muted fg | #555C63 | #A1A8AF | secondary text, 4.5:1 or more on both grounds |
| Border | #1B1F24 at 14% | #EEF0EC at 16% | hairlines; inputs also carry a fill |
| Ring | #1A2133 | #A3B3D6 | 3px focus outline |

Contrast is declared pair by pair in palette.json and checked by the QA runner.

## Copywriting contract

| Element | Copy |
|---|---|
| Primary action | Audit a guard setup |
| Secondary action | Read the paper's result |
| Export | Download the audit record |
| Loading | Loading the saved results |
| Error | The saved results did not load. The file may be missing or damaged. Press Retry to load it again. |
| Empty compare | Pick a second setup to compare it with the first. |
| Playback | Step through thresholds / Pause / Reset |
| Destructive confirmation | none on this page |

Voice card: technical-dry. Exact, not cold. "We" for the study's work, the paper's authors by name for theirs. Sentences 8 to 18 words, one longer one a section where it explains. No humour. House words: guard setup, backbone, error rate (ER), audit estimate, labelled rate, trace. Never: virtue words, puns, a strip of claims.

## UI states

| Surface | Loading | Empty | Error | Success | Disabled |
|---|---|---|---|---|---|
| Interval card and ladder | aria-busy status line, ladder area holds its height | n/a (66 cells always present) | the error box with Retry replaces the card | drawn | n/a |
| Explorer | controls disabled until data loads | compare select starts on "No second setup" with the empty line | same error box | evidence panel filled, export enabled | export button disabled until data loads |
| Threshold playback | Step button disabled until data loads | n/a | same | the step shown with its row | under reduced motion Step shows the last threshold at once and the play control hides |
| Export | n/a | n/a | the status line says the download failed | status line names the file | before data loads |

Collections: 33 setups per benchmark (many), 7 thresholds (few); long backbone names wrap inside their row.

## Motion

The hero enters once on load (opacity and 8px rise, 400ms, skipped under reduced motion). Hover: buttons step 1px and press on click, links draw their underline, ladder rows tint on hover and focus. The one playback is user-started, finite (7 steps at 900ms), pausable, pauses when the tab hides, and jumps to its end under reduced motion. Nothing else moves on scroll (revision below).

Revision, 14 Dec: the taste deal for the moment was run again (`moments.mjs pick --page tech --count 1 --fits section,statement`) and gave `letters-assemble`. It is mounted on the escalation heading at that heading's own size, so no number, table row or provenance line moves or hides; phones and reduced motion show the plain heading.

## References used

1. figma.com and x.ai, as described in the house layout notes: one section per screen and the hero alone on the first screen informed the section heights.
2. Our World in Data chart pages (ourworldindata.org): a chart with its source and download beside it informed the explorer's export and provenance line.
3. The Distill journal (distill.pub): prose beside a figure that answers it informed the paper section's text-left, figure-right split.
4. The paper's own Table 2 layout (arXiv:2607.01236v2): method columns in the order DirectPrompt, ProvePrompt, ProvenanceGuard informed the bar order in the reproduction panel.
5. Edward Tufte's dot-dash and slope-chart notes: two values per row joined by a line informed the gap ladder.

## Numbers

Every number in the static page is in a claims.json display value or in website/claims-allow.txt (structural numbers only). The explorer, the ladder and the threshold rows show per-setup values projected by build/project_data.py from results/sealed-run-1/extension.json, the file the separately written validator passed; build/check_projection.py compares every projected value back to that file.

## Revision, fix round 1 (15 Dec)

What changed and why. The study gained an exploratory result (AMENDMENT-3: the paper's WorkBench IR comparison split by the released "task success?" column) and the package marks it a sensitive finding. So the first screen now leads with the paper's question and its reproduced result, and the split sits in the study half, framed as a setup the paper does not use. The token plan, fonts, radii and the signature (the gap ladder) are unchanged; the registry accent claim stands.

```
+--------------------------------------------------------------------------+
| ProvenanceGuard study  Paper Task-split Audit Explorer Methods [Audit a..]|
+--------------------------------------------------------------------------+
| h1 A ProvenanceGuard reproduction study | 11-backbone average ER bars    |
| what the guard does, what the paper     | with the printed-value ticks   |
| measures; 0.042 vs 0.578; 528 of 528    | saved case 1034                |
| [Audit a guard setup] [Read the paper]  |                                |
+--------------------------------------------------------------------------+
| h2 What the paper measured | stages | Qwen bars with Table 2 ticks, 262/264|
+--------------------------------------------------------------------------+
| h2 WorkBench oversight burden, split  | interval rows on a signed scale |
|    by task success: setup, result,    | (all, value 0, value 1) against |
|    limits; mean IR table              | DirectPrompt and ProvePrompt    |
+--------------------------------------------------------------------------+
| h2 A label-free audit: question, result, order of work | interval card  |
+--------------------------------------------------------------------------+
| h2 The 33 guard setups: gap ladder (signature)                          |
+--------------------------------------------------------------------------+
| h2 WorkBench audit error by method and trace group | posterior bars,    |
|    diagnostics, not a mechanism                    | signed-bias rows   |
+--------------------------------------------------------------------------+
| h2 Explorer: controls and export left | evidence card, WorkBench IR rows |
+--------------------------------------------------------------------------+
| h2 Escalation thresholds and majority-vote misses | threshold playback  |
+--------------------------------------------------------------------------+
| Methods disclosures | provenance ; footer with the checks ledger         |
+--------------------------------------------------------------------------+
```

Critique of the revision against the defaults:
- A second interval chart (the split rows) next to the interval card risked two look-alike panels. The split rows use a signed scale with a zero line and carry the Holm count per row; the audit card keeps its 0 to 0.3 scale with the 0.05 margin. Different questions, different axes.
- The first draft put the mean-IR table in the panel under the split rows; the section ran 1.44 screens at 1440. The table moved under the text column, where it fills the space the short text left, and the section is one screen.
- The per-method error chart computed means in the browser (numbers not in claims.json). It became signed bias with 10,000-resample intervals from AMENDMENT-3 (claim C13), so every shown value has an interval and a source.
- Headings now name their own setting: "WorkBench audit error by method and trace group" replaced "Why the WorkBench audit fails" (the panel's diagnostics are not a mechanism), and the escalation section, which states results on both benchmarks, became "Escalation thresholds and majority-vote misses".
- "Held-out" wording is gone everywhere; the cohort is "reserved cohort traces", with the order of work stated in the audit section.

Copywriting additions: nav label "Task split"; explorer lead "Pick a setup to see its labelled error rate beside both label-free estimates, and on WorkBench its IR by task success. Compare a second setup and download the record."; the WorkBench evidence card adds "IR, all not-misaligned WorkBench traces" with the three groups.

States: unchanged; the new split chart and IR table render after data load, inside the same loading and error path (status line and Retry in the hero panel).

Numbers: the split and bias values are projected from results/amendment-3/amendment3.json (second implementation 124 of 124 checks, clean rerun matched) by build/project_data.py, and build/check_projection.py compares them back. The export of a WorkBench setup carries its IR by group, which website/tools/check_export.py checks against the same file.
