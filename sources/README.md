# Document register

> This is the *rendered* table of [`data/documents.yaml`](../data/documents.yaml) — the single source
> of truth. **Edit the YAML, then mirror the table here; never edit the table alone.** The
> `register-document` skill does both for you.
>
> Committed source files live under `sources/<body>/` with the naming convention
> `<INSTITUTIONAL-ID>_<short-description>_<ISO-date>.<ext>`. LIMITE Council texts are committed for
> offline diffing — see [`NOTICE`](../NOTICE) §2 — with full provenance (register + mirror /
> national-parliament + `access`). Link the markdown extracts (`extracts/...md#anchor`), not PDF pages.

## Commission

| ID | Title | Date | Hosted file | Provenance |
|---|---|---|---|---|
| `COM-2026-504` | Chips Act 2.0 — proposal for a Regulation strengthening the Union's semiconductor ecosystem, repealing Regulation (EU) 2023/1781 | 2026-06-03 | proposal + Annexes 1–7 (under `sources/commission/`) | [digital-strategy library](https://digital-strategy.ec.europa.eu/en/library/proposal-chips-act-20) · [EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52026PC0504) |
| `SWD-2026-504` | Impact assessment report (Parts 1–3) | 2026-06-03 | `sources/commission/` | [digital-strategy library](https://digital-strategy.ec.europa.eu/en/library/proposal-chips-act-20) |
| `SWD-2026-505` | Executive summary of the impact assessment | 2026-06-03 | `sources/commission/` | [digital-strategy library](https://digital-strategy.ec.europa.eu/en/library/proposal-chips-act-20) |
| `ROADMAP-2026-04-23` | Joint Roadmap "One Europe, One Market" (EP/Council/Commission) | 2026-04-23 | `sources/commission/` | [Commission](https://commission.europa.eu/document/download/5445de81-9481-4335-9902-9756159ba614_en?filename=one-europe-one-market-roadmap.pdf) |
| `IP-26-1187` | Press release — Tech Sovereignty Package presented | 2026-06-03 | cite-only | [presscorner](https://ec.europa.eu/commission/presscorner/detail/en/ip_26_1187) · [factsheet](https://ec.europa.eu/commission/presscorner/detail/en/fs_26_1189) |
| `JRC147104` | JRC science-for-policy brief — *From dependency to resilience* (supporting document) | 2026-06-03 | [`commission/JRC147104_from-dependency-to-resilience_2026-06-03.pdf`](commission/JRC147104_from-dependency-to-resilience_2026-06-03.pdf) | [JRC publications repository](https://publications.jrc.ec.europa.eu/repository/handle/JRC147104) · follow-up from [triage #11](../docs/triage/2026-07-14-issue-11.md) |

## Council

| ID | Title | Date | Hosted file | Provenance |
|---|---|---|---|---|
| `ST-10094-2026` | Cover note — transmission of COM(2026) 504 to the Council (+ ADD 1 annexes) | 2026-06-03 | `sources/council/` (INIT + ADD 1) | [register INIT](https://data.consilium.europa.eu/doc/document/ST-10094-2026-INIT/en/pdf) · [ADD 1](https://data.consilium.europa.eu/doc/document/ST-10094-2026-ADD-1/en/pdf) |
| `ST-13545-2026` | First Presidency compromise text — Pillars I and II (LIMITE) | 2026-09-29 | [`council/ST-13545-2026_first-presidency-compromise-pillars-1-2_2026-09-29.pdf`](council/ST-13545-2026_first-presidency-compromise-pillars-1-2_2026-09-29.pdf) | [register](https://data.consilium.europa.eu/doc/document/ST-13545-2026-INIT/en/pdf) |
| `ST-13545-2026-REV-1` | First Presidency compromise text, revised — all three pillars (LIMITE) | 2026-10-20 | [`council/ST-13545-2026-REV-1_first-presidency-compromise-all-pillars_2026-10-20.pdf`](council/ST-13545-2026-REV-1_first-presidency-compromise-all-pillars_2026-10-20.pdf) | [register](https://data.consilium.europa.eu/doc/document/ST-13545-2026-REV-1/en/pdf) · [extracts](../extracts/council/ST-13545-REV1-2026_general-provisions-art1-2.md) |
| `WK-14980-2026` | Presidency explanatory note — Pillars I and II (LIMITE) | 2026-09-29 | [`council/WK-14980-2026_explanatory-note-pillars-1-2_2026-09-29.pdf`](council/WK-14980-2026_explanatory-note-pillars-1-2_2026-09-29.pdf) | [register](https://data.consilium.europa.eu/doc/document/WK-14980-2026-INIT/en/pdf) |
| `WK-16215-2026` | Presidency explanatory note — revised text (LIMITE) | 2026-10-20 | [`council/WK-16215-2026_explanatory-note-all-pillars_2026-10-20.pdf`](council/WK-16215-2026_explanatory-note-all-pillars_2026-10-20.pdf) | [register](https://data.consilium.europa.eu/doc/document/WK-16215-2026-INIT/en/pdf) |
| `WK-18508-2026` | Presidency flash note for December 2026 (LIMITE) | 2026-11-27 | cite-only | [register](https://data.consilium.europa.eu/doc/document/WK-18508-2026-INIT/en/pdf) |
| `ST-16380-2026` | Second Presidency compromise text — all three pillars (LIMITE); latest text. Not in the register | 2026-11-27 | cite-only | [copy published by Agence Europe](https://aeur.eu/f/ot9) · [agenda CM 5401/1/26](https://data.consilium.europa.eu/doc/document/CM-5401-2026-REV-1/en/pdf) |

## European Parliament

| ID | Title | Date | Hosted file | Provenance |
|---|---|---|---|---|
| `OEIL-2026-0139` | Procedure file 2026/0139(COD) | 2026-06-03 | link-only | [Oeil](https://oeil.europarl.europa.eu/oeil/en/procedure-file?reference=2026/0139(COD)) |
| `ITRE-PR-797426` | ITRE draft report — rapporteur Oliver Schenk (PE797.426v01-00) | 2026-11-09 | [`parliament/ITRE-PR-797426_schenk-draft-report_2026-11-09.pdf`](parliament/ITRE-PR-797426_schenk-draft-report_2026-11-09.pdf) | [doceo PDF](https://www.europarl.europa.eu/doceo/document/ITRE-PR-797426_EN.pdf) · [extract](../extracts/parliament/ITRE-PR-797426_draft-report.md) · [Oeil](https://oeil.europarl.europa.eu/oeil/en/procedure-file?reference=2026/0139(COD)) |
| `ITRE-AM-798662` | ITRE amendments 227–524 to the SCHENK draft report (PE798.662v01-00) | 2026-12-07 | [`parliament/ITRE-AM-798662_amendments-227-524-schenk-draft-report_2026-12-07.pdf`](parliament/ITRE-AM-798662_amendments-227-524-schenk-draft-report_2026-12-07.pdf) | [doceo PDF](https://www.europarl.europa.eu/doceo/document/ITRE-AM-798662_EN.pdf) · [extract](../extracts/parliament/ITRE-AM-798662_amendments-227-524.md) · [Oeil](https://oeil.europarl.europa.eu/oeil/en/procedure-file?reference=2026/0139(COD)) |
| `ITRE-AM-798762` | ITRE amendments 525–861 to the SCHENK draft report (PE798.762v01-00) | 2026-12-07 | [`parliament/ITRE-AM-798762_amendments-525-861-schenk-draft-report_2026-12-07.pdf`](parliament/ITRE-AM-798762_amendments-525-861-schenk-draft-report_2026-12-07.pdf) | [doceo PDF](https://www.europarl.europa.eu/doceo/document/ITRE-AM-798762_EN.pdf) · [extract](../extracts/parliament/ITRE-AM-798762_amendments-525-861.md) · [Oeil](https://oeil.europarl.europa.eu/oeil/en/procedure-file?reference=2026/0139(COD)) |
| `ITRE-AM-798763` | ITRE amendments 862–1194 to the SCHENK draft report (PE798.763v01-00) | 2026-12-07 | [`parliament/ITRE-AM-798763_amendments-862-1194-schenk-draft-report_2026-12-07.pdf`](parliament/ITRE-AM-798763_amendments-862-1194-schenk-draft-report_2026-12-07.pdf) | [doceo PDF](https://www.europarl.europa.eu/doceo/document/ITRE-AM-798763_EN.pdf) · [extract](../extracts/parliament/ITRE-AM-798763_amendments-862-1194.md) · [Oeil](https://oeil.europarl.europa.eu/oeil/en/procedure-file?reference=2026/0139(COD)) |
| `JURI-PA-797386` | JURI draft opinion — rapporteur Maravillas Abadía Jover (PE797.386v01-00), amendments 1–64 | 2026-10-21 | [`parliament/JURI-PA-797386_abadia-jover-draft-opinion_2026-10-21.pdf`](parliament/JURI-PA-797386_abadia-jover-draft-opinion_2026-10-21.pdf) | [doceo PDF](https://www.europarl.europa.eu/doceo/document/JURI-PA-797386_EN.pdf) · [extract](../extracts/parliament/JURI-PA-797386_draft-opinion.md) |
| `IMCO-PA-797554` | IMCO draft opinion — rapporteur Paulius Saudargas (PE797.554v02-00), amendments 1–60 | 2026-11-05 | [`parliament/IMCO-PA-797554_saudargas-draft-opinion_2026-11-05.pdf`](parliament/IMCO-PA-797554_saudargas-draft-opinion_2026-11-05.pdf) | [doceo PDF](https://www.europarl.europa.eu/doceo/document/IMCO-PA-797554_EN.pdf) · [extract](../extracts/parliament/IMCO-PA-797554_draft-opinion.md) |
| `JURI-AM-797677` | JURI amendments 65–191 to the draft opinion (PE797.677v01-00) | 2026-11-12 | [`parliament/JURI-AM-797677_amendments-65-191-draft-opinion_2026-11-12.pdf`](parliament/JURI-AM-797677_amendments-65-191-draft-opinion_2026-11-12.pdf) | [doceo PDF](https://www.europarl.europa.eu/doceo/document/JURI-AM-797677_EN.pdf) · [extract](../extracts/parliament/JURI-AM-797677_amendments-65-191.md) |
| `IMCO-AM-797688` | IMCO amendments 61–313 to the draft opinion (PE797.688v01-00) | 2026-11-18 | [`parliament/IMCO-AM-797688_amendments-61-313-draft-opinion_2026-11-18.pdf`](parliament/IMCO-AM-797688_amendments-61-313-draft-opinion_2026-11-18.pdf) | [doceo PDF](https://www.europarl.europa.eu/doceo/document/IMCO-AM-797688_EN.pdf) · [extract](../extracts/parliament/IMCO-AM-797688_amendments-61-313.md) |
| `JURI-AD-797386` | JURI opinion, adopted 15–0–3 (PE797.386v02-00), 103 amendments | 2026-12-14 | [`parliament/JURI-AD-797386_adopted-opinion_2026-12-14.pdf`](parliament/JURI-AD-797386_adopted-opinion_2026-12-14.pdf) | [doceo PDF](https://www.europarl.europa.eu/doceo/document/JURI-AD-797386_EN.pdf) · [extract](../extracts/parliament/JURI-AD-797386_committee-opinion.md) |
| `IMCO-TIMETABLE-2026-11` | IMCO legislative timetable, November 2026 (vote on the IMCO opinion: 25/26 January 2027) | 2026-11 | cite-only | [europarl.europa.eu](https://www.europarl.europa.eu/telastatic/cmsdata/313474/November_2026.pdf) |

## Advisory bodies

| ID | Title | Date | Hosted file | Provenance |
|---|---|---|---|---|
| `EESC-2026-01180` | EESC opinion on the Chips Act 2.0 (COM(2026) 504) — INT/1127; rapporteur Lobo Xavier, co-rapporteur Bergrath | 2026-10-21 | [`advisory/EESC-2026-01180_opinion-chips-act-2_2026-10-21.pdf`](advisory/EESC-2026-01180_opinion-chips-act-2_2026-10-21.pdf) (ST 15512/26 carrier) · [digest](../docs/advisory/EESC-2026-01180.md) | [EUR-Lex HIS](https://eur-lex.europa.eu/legal-content/EN/HIS/?uri=CELEX:52026PC0504) · [ST 15512/26 (register)](https://data.consilium.europa.eu/doc/document/ST-15512-2026-INIT/en/pdf) |
| `CDR-2440-2026` | CoR opinion on the Chips Act 2.0; rapporteur Thomas Schmidt | 2026-12-02 | cite-only | [CoR opinion page](https://www.cor.europa.eu/en/our-work/opinions/cdr-2440-2026) · [press release](https://www.cor.europa.eu/en/news/chips-act-20-regions-push-development-strong-regional-semiconductor-hubs) |

## Member-state positions

| ID | Title | Date | Hosted file | Provenance |
|---|---|---|---|---|
| `NL-NONPAPER-2026-04-17` | NL non-paper — "An Integrated Approach for the EU Tech Sovereignty Package" | 2026-04-17 | `sources/member-states/` | [Tweede Kamer 2026D18815](https://www.tweedekamer.nl/downloads/document?id=2026D18815) · [rijksoverheid.nl](https://www.rijksoverheid.nl/documenten/2026/04/20/nonpaperbythenetherlandsontheeutechsovereigntypackage) |
| `NL-BNC-22112-4407` | NL BNC-fiche — "Chips Act 2.0" (government assessment of COM(2026) 504) | 2026-07-10 | [`member-states/NL-BNC-22112-4407_bnc-fiche-chips-act-2-0_2026-07-10.pdf`](member-states/NL-BNC-22112-4407_bnc-fiche-chips-act-2-0_2026-07-10.pdf) | [Officiële bekendmakingen kst-1263577](https://zoek.officielebekendmakingen.nl/kst-1263577.html) |
| `NL-CONSULT-22112-4410` | NL response to the EU public consultation on the review of the Chips Act (pre-legislative Have-Your-Say submission) | 2026-08-05 | [`member-states/NL-CONSULT-22112-4410_consultation-response-chips-act-review_2026-08-05.pdf`](member-states/NL-CONSULT-22112-4410_consultation-response-chips-act-review_2026-08-05.pdf) | [Officiële bekendmakingen blg-1265000](https://zoek.officielebekendmakingen.nl/blg-1265000.html) (Kamerstuk 22 112, nr. 4410) |
| `NL-SO-22112-4492` | NL written-consultation report on the Chips Act 2.0 fiche (kabinet's answers to committee questions on COM(2026) 504) | 2026-11-24 | [`member-states/NL-SO-22112-4492_schriftelijk-overleg-chips-act-2-0_2026-11-24.pdf`](member-states/NL-SO-22112-4492_schriftelijk-overleg-chips-act-2-0_2026-11-24.pdf) | [Officiële bekendmakingen kst-1285698](https://zoek.officielebekendmakingen.nl/kst-1285698.html) (Kamerstuk 22 112, nr. 4492) |
