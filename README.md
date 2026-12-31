# Italian work accident declaration measurement audit, 2025-2026

Reproducible measurement audit of the Italian INAIL work accident declaration
statistics: national monthly tables, national semestral tables, 20 regional
monthly CSV archives (1,016,227 records), case-level OpenData API extracts and
the Eurostat ESAW series for Italy, 2008-2024.

## What the study does

- Tests closure of the national monthly tables, the 20 regional archives
  against all 80 cells of table B1.2, the Lombardy table, the API extracts and
  the semestral components.
- Decomposes the revision between the 30 September and 31 October 2026
  snapshots: January-October 2026 declarations 518,886 versus 497,341 in 2025
  (+4.33%), October 2026 55,130 versus 56,161 (-1.84%), fatal 951 versus 896;
  of the 61,007 snapshot increment, 5,877 (9.63%) were backfill to
  January-September and the archive estimate (6,064) exceeded it by 187,
  decomposing into a September layer (97) and a January-August layer (90).
- Measures reporting lag and right truncation: median 2 days, 90th percentile
  6 days, 99th percentile 22 days; the maximum lag by accident month shrank
  from 296 days in January 2026 to 28 days in October 2026.
- Examines non-determinate classification by denominator: overall 2026 sector
  ND 37.84% and tariff ND 37.85%, but 21.34% within Gestione I, exactly the
  table-level B1.1.1 share; state (87,569) and agricultural (21,380) records
  are all ND, so 196,414 = 87,465 + 87,569 + 21,380.
- Describes the 2025 approval funnel (600,840 declarations; 65.96% positive,
  52.72% compensated, mean temporary disability 35.17 days) and compares with
  Eurostat ESAW (2024: 262,818 non-fatal, 482 fatal; INAIL 2025/ESAW 2024
  count ratios 2.29 and 2.54 as order-of-magnitude checks).
- Runs eight sensitivity analyses including the external ESAW comparison.

## Repository layout

- `data/panels/`: 7 derived CSV panels (monthly, regional, snapshot
  revision, snapshot month decomposition, ND structure, semestral funnel,
  Eurostat ESAW 2008-2024).
- `data/source_snapshots/`: 66 frozen official source files, pages and
  archive zips with byte sizes and SHA-256 hashes recorded in the stage
  manifests.
- `data/stage1/` and `data/stage2/`: stage 1 feasibility outputs and stage 2
  data dictionary, analysis plan, results, verification and source manifest.
- `figures/`: two 600 dpi figures (PNG and LZW TIFF), their source CSVs, figure
  captions and the figure source manifest.
- `docs/`: STROBE checklist versions, supplementary tables S1-S9, number
  traceability tables, Gate B review records and stage records.
- `gates/`: quality gate report, numbers reconciliation JSON files, doc and
  Gate B metadata, figure verification outputs.
- `scripts/`: extraction, verification, figure, reconciliation and gate scripts
  for stages 1-3. Scripts and text files that contain author-identifying strings
  are excluded and listed in `public_repo_it_stage_report.json`.

## Reproduction notes

All values derive from the frozen official files listed in Supplementary Table
S8; no value is imputed. The stage 2 build script ran 841 assertions and an
independent second parser checked 60 conditions and 1,934 cells without failure
(`scripts/stage2/verify_it_stage2.py`). The stage 3 reconciliation scripts
check the manuscript numbers against the panels; `scripts/stage3/`
`verify_figures_it.py` checks the figures against their source CSVs. Python 3.14
with PyMuPDF, matplotlib and Pillow is used.

## Notes

- This repository contains no manuscript copy and no author-identifying text.
- The audit describes the published Italian aggregate and anonymous case-level
  series; it makes no causal claim and reports no incidence rates.
- Counts are published values; comparisons with ESAW 2024 and archive backfill
  estimates are stated as order-of-magnitude or assumption-conditional checks.

## Revision v0.5 (31 December 2026)

The journal editor returned the manuscript for revision and re-registration
on 31 December 2026 because split tables are not permitted and each
individual table must carry a single table number. The 31 December 2026
revision (v0.5) therefore presents five single-numbered tables in the main
text: Table 1 monthly declarations, Table 2 snapshot revision decomposition,
Table 3 reporting lag distribution, Table 4 non-determinate shares by
management branch, Table 5 semestral approval funnel. The former regional
distribution summary is Supplementary Table S9, and the former selected-year
Eurostat panel is covered by Supplementary Table S6 (full 2008-2024 series).
The tables and figures total 7, within the journal limit. No number,
analysis or conclusion changed. v0.5 documents (`STROBE_checklist_en_v5_Italy.md`,
`Supplementary_Tables_S1_S9_Italy.md`, `Numbers_traceability_stage3_v05_Italy.md`),
gate records and scripts are included in `docs/`, `gates/` and `scripts/stage3/`.
