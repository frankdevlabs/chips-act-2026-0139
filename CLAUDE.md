# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

> **Built from the [EU legislative-tracker template](https://github.com/frankdevlabs/eu-legislative-tracker-template).**
> The file this repo follows is defined once in [`tracker.yaml`](tracker.yaml); identity values in the
> static docs are filled from it by `python3 bootstrap.py` (safe to re-run after editing tracker.yaml).

## What this repo is

A personal, open **legislative tracker** — not a software project. It follows one EU file:
**2026/0139 (COD)**, the Commission's *Chips Act 2.0* proposal **COM(2026) 504 final** (2026-06-03)
on the strand: Union semiconductor ecosystem — Chips for Europe Initiative 2.0 (Grand Challenges, Demand Accelerators, chip innovation procurement), strategic projects and fast-track permitting (≤12 months), European Semiconductor Regions of Excellence, supply-chain monitoring and crisis response, European Semiconductor Board. (These facts come from [`tracker.yaml`](tracker.yaml).)

**Scope guard:** this repo tracks `2026/0139 (COD)` **only**. It is *not* `2026/0138 (COD)`
(Cloud and AI Development Act (CADA, COM(2026) 502) — the other legislative half of the same Tech Sovereignty Package; tracked in its own sibling repo) — a separate file. Keep them apart. The authoritative scope is
[`tracker.yaml`](tracker.yaml) (`file_id` vs `keep_apart`).

There is no build, no app, no test suite. The "code" is Markdown + YAML + three Python skill drivers.

## Three-layer architecture (the big picture)

The repo deliberately separates three layers so links stay stable as the file evolves:

| Layer | Folder | What it is | Mutability |
|---|---|---|---|
| **Primary sources** | `sources/` | Register of every official document; PDFs/DOCX committed (incl. LIMITE — see `NOTICE` §2) | append-only |
| **Operative-text extracts** | `extracts/` | Diffable plain-text transcriptions of the operative articles, one set per version | versioned |
| **Analysis** | `docs/` | Human-readable analysis linking *down* into the two layers above | living |

`extracts/commission/` is the **base text** (the Commission proposal — the diff baseline).
`extracts/council/` holds one file-set **per Council compromise version** (`ST-<nnnn>-<yyyy>`),
structured identically so `git diff` between versions is meaningful. The slices in each set are listed
in [`tracker.yaml`](tracker.yaml) (`extract_slices`) — for this file they follow COM(2026) 504's own
Chapter/Section groupings (`_general-provisions-art1-2` … `_recitals`). The **Commission baseline is
transcribed** (12 files, anchors `article-N`/`recital-N`); the first Council
compromise is transcribed in its revised version, ST 13545/1/26 REV 1 (`ST-13545-REV1-2026_<slice>.md`).
`extracts/parliament/` holds **EP committee texts** (draft opinions, draft reports, tabled amendments),
**one file per committee document** (`<CMTE>-PA-<number>_draft-opinion.md`, …). These are *not*
consolidated like the Council texts — they are discrete numbered amendments in two-column tables,
transcribed as tabled (see `extracts/parliament/_TRANSCRIPTION_GUIDE.md`). This layer is **optional** —
relevant only while the file has a live EP stage. **ITRE leads** (rapporteur Schenk); **IMCO** and **JURI** give opinions.

## Single sources of truth (don't hand-edit downstream copies)

- **`data/documents.yaml`** is the canonical document register. `sources/README.md` is its *rendered*
  table — edit the YAML, then update the table to match. Never edit the table alone.
- **`data/tracker-state.yaml`** is **auto-maintained by the daily tracker routine** (a scheduled remote
  agent that hashes watched source pages T1-*/T2-*/T3-*). The header says "Do not edit by hand" — respect it.
- **`data/positions.csv`** backs the institutional/provision comparison; keep it in sync with the
  `docs/provisions/*` and `docs/institutional-positions.md` prose.
- **`STATUS.md`** is the one-screen current snapshot (format spec: `docs/reporting-standard.md`);
  **`TIMELINE.md`** is the full sourced chronology. `STATUS.md`'s "What changed" table (headline subset) and
  its full counterpart **`docs/what-changed.md`** (every tracked provision, deep-linked to the operative
  extracts) are the authority on what moved vs earlier reporting — consult them before asserting a feature
  of the proposal (features are routinely deleted/moved between compromise versions).

## Adding a Council compromise text (the core workflow)

When asked to transcribe / add a new ST compromise version, **use the `transcribe-council-extract` skill**.
The canonical faithfulness rules live in `extracts/council/_TRANSCRIPTION_GUIDE.md` — read it first;
`extracts/commission/_TRANSCRIPTION_GUIDE.md` adapts them for the base text.

Why this is non-trivial: the PDFs carry tracked changes (~~strikethrough~~ = deletion, **bold** = addition).
Plain `pdftotext`/`get_text()` **destroys that formatting** and merges old+new tokens (e.g. `9672 hours`
for "~~72~~ **96** hours"), silently producing *wrong legal text*. The skill's `pdf_changes.py` recovers
the markup from the PDF's structure; `render_pdf.py` page images are the cross-check (esp. for inline
single-number/short-word swaps, which `pdf_changes.py` can flip). Both must agree before committing.

Driver commands (run from repo root; `pip install pymupdf cffi` first — `cffi` is required):

```bash
# 1. Map every change (DELETED/NEW/AMENDED) before writing — the guardrail
python3 .claude/skills/transcribe-council-extract/pdf_changes.py "<source.pdf>" --all --mode summary
# 2. Extract consolidated + marked text to transcribe from
python3 .claude/skills/transcribe-council-extract/pdf_changes.py "<source.pdf>" --pages 2-16 --mode both
# 3. Visual cross-check (read the /tmp/*.png with the Read tool; start with the cover page)
python3 .claude/skills/transcribe-council-extract/render_pdf.py "<source.pdf>" --pages 1,18,19
# 4. Internal link + #anchor check (must end "0 broken") — mirrors the lychee CI
python3 .claude/skills/transcribe-council-extract/linkcheck.py .
```

Transcribe the **consolidated** result (changes applied, markup not reproduced), using the document's
**own** article/recital numbering (numbering shifts between versions — never copy a later version's numbers
onto an earlier text). Mark whole-provision deletions `[DELETED in ST <nnnn>/26]`, undecided source
brackets `[...]` preserved as-is, illegible passages `[illegible in source]`. Then branch
`extracts/st-<nnnn>-<yyyy>`, commit the file-set (not the `/tmp` PNGs), and PR to `main`.

## Adding an EP committee text (draft opinion / report / amendments)

When a Parliament committee text on the file appears (from the committees in `tracker.yaml`
`co_legislators.parliament` — ITRE leads; IMCO and JURI give opinions), **use the `transcribe-parliament-extract` skill**; rules live in
`extracts/parliament/_TRANSCRIPTION_GUIDE.md`. Unlike Council texts there is no tracked-change redline
to recover — transcribe the discrete amendments as tabled (so `pdf_changes.py` does **not** apply). The
**primary** read method is the **Read tool on the committed PDF** (it renders the pages); `render_pdf.py`
is an optional cross-check only if pymupdf is available.

Two recurring traps:
- **Scope.** A committee can opine on *both* sibling files — confirm the doc's own interinstitutional
  reference matches this repo's `file_id` (`2026/0139 (COD)`), not the `keep_apart` sibling CADA
  (`2026/0138 (COD)`). Check the rapporteur too (the same committee can have a different rapporteur on
  each sibling file). A listing-page summary can mis-attribute a row; the cover page is the tie-breaker.
- **doceo is WAF-blocked.** `www.europarl.europa.eu/doceo/...` returns HTTP 202 (AWS-WAF JS challenge)
  to all non-browser clients, for both `.pdf` and `.docx` — `curl`/WebFetch get 0 bytes. Confirm
  existence/metadata via the committee *documents* pages and OEIL, but obtain the operative text with the shared fetcher — `python3 $HOME/law-tracker/lib/fetch_blocked_doc.py "<doceo-url>" "sources/parliament/<DOC-ID>_<slug>_<date>.pdf"` (tiers curl-impersonate → headless Chromium and solves the AWS-WAF; setup in `~/law-tracker/lib/SETUP.md`) — commit it under `sources/parliament/`, then transcribe. If the fetcher fails, fall back to a manual browser download or a non-WAF mirror. If
  only metadata is confirmed, register metadata-only and set `pending_operative_text: true` — never
  assert per-provision content from a screenshot or a journalist's summary.

## Conventions

- **Relative links only** inside the repo — never `github.com/...` absolute URLs (they break on rename/fork/mirror).
- **Deep-link into `extracts/*.md#anchor`, not `sources/*.pdf#page`** — GitHub's PDF viewer can't anchor to a page.
- **Document naming:** `<INSTITUTIONAL-ID>_<short-description>_<ISO-date>.<ext>` — stable number first, ISO
  date last, so chronological sort works (e.g. `ST-10094-2026_cover-note-proposal_2026-06-03.pdf`).
- **Link checking (CI):** `lychee` runs on push/PR/weekly via `.github/workflows/link-check.yml`, configured
  by `lychee.toml`. Internal links are checked strictly; some external hosts (consilium register, EUR-Lex,
  Oeil, LinkedIn) are excluded because they bot-block or 404 for unreleased LIMITE docs.

## Disclaimer

Personal project, **not legal advice**, not any employer's view (`DISCLAIMER.md`). Original commentary is
CC BY 4.0 (`LICENSE`); EU documents and third-party works are not (`NOTICE`). Extracts are working
transcriptions — verify against the authoritative source before relying on them.
