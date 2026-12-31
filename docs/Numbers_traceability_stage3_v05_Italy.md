# Numeric traceability: Italy stage-3 v0.5 manuscript

- Manuscript: `Manuscript_draft_v0.5.md` (SHA-256 `0ade584b429ef8af…`)
- Date: 2026-12-31
- Checks: 142/142 passed, 0 failed
- Machine-readable record: `stage3_v05_numbers_reconciliation.json`

## A_structure

| Check | Result | Detail |
|---|---|---|
| title present | PASS |  |
| abstract has 4 headings in order | PASS | ['Objectives', 'Methods', 'Results', 'Conclusions'] |
| abstract <= 250 words | PASS | 249 words |
| keywords 3-6 MeSH terms | PASS | 5 |
| key message <= 100 words | PASS | 93 words |
| main text Introduction-Discussion <= 3500 words (incl headings) | PASS | 3488 |
| main text <= 3500 words (excl headings) | PASS | 3435 |
| 5 tables and 2 figures (7 <= 7 combined limit) | PASS | (['1', '2', '3', '4', '5'], ['1', '2']) |
| no split-table or letter-suffixed table reference in main file | PASS |  |
| blind main file (no author identifiers) | PASS | forbidden identifier scan |
| STROBE sentence present | PASS |  |
| supplementary tables S6, S8 and S9 referenced in body | PASS |  |
| references <= 50 | PASS | 23 |
| E&H self-citations >= 3 | PASS | [12, 13, 14, 15, 16] |
| E&H self-cites present [12,13,14,15,16] | PASS | [12, 13, 14, 15, 16] |
| citations first appear in order 1..23 | PASS | [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23] |
| every reference 1..23 cited | PASS | 23 cited |
| all bracketed digit groups are valid citations | PASS |  |

## B_abstract

| Check | Result | Detail |
|---|---|---|
| all abstract numbers found verbatim in main body | PASS | [] |

## C_table1

| Check | Result | Detail |
|---|---|---|
| 11 data rows (10 months + total) | PASS | 11 |
| monthly rows match panel (cases, change, late, deaths, ND) | PASS |  |
| total row matches national B1/B2/lag/ND | PASS | got ['497,341', '518,886', '4.33', '9.18', '9.34', '896', '951', '37.84'] exp ['497,341', '518,886', '4.33', '9.18', '9.34', '896', '951', '37.84'] |

## D_table2

| Check | Result | Detail |
|---|---|---|
| Table 2 snapshot rows match stage2 results | PASS |  |
| snapshot identity 2026: 457879+55130+5877=518886 | PASS |  |
| snapshot identity 2025: 435883+56161+5297=497341 | PASS |  |
| residual decomposition 187=97+90, 167=91+76 | PASS |  |
| zip minus snapshot = archive - snapshot backfill | PASS |  |
| Table 3 lag rows match stage2 results | PASS |  |
| cleaned 0-365 lag sensitivity unchanged (median 2, p90 6, late 9.18/9.34) | PASS |  |
| monthly max lag 2026 296->28 and 2025 293->30 | PASS | ([296, 258, 231, 200, 173, 147, 118, 86, 56, 28], [293, 261, 226, 207, 173, 136, 122, 84, 60, 30]) |
| late share Jan-Sep 2026 range 8.12-11.79 | PASS | (8.12, 11.79) |
| August 2025 lowest cases 34587 late 13.16; 2026 36780 late 11.16 | PASS |  |

## E_table3

| Check | Result | Detail |
|---|---|---|
| Table 4 national/gestione rows match stage2 results | PASS |  |
| B1.1.1 Non determinata 2025=79519 (20.27) and 2026=87465 (21.34) | PASS |  |
| gestione sums: 196414=87465+87569+21380 and 184465=79519+83310+21636 | PASS |  |
| gestione I restricted tariff share equals table share (21.34 / 20.27) | PASS |  |
| regional sector ND min 25.34 VdA max 48.25 Basilicata | PASS |  |
| regional tariff ND min 31.70 Campania max 49.37 Trentino | PASS |  |
| regional medians 37.71 / 37.33 / 9.22 | PASS | (37.71, 37.33, 9.22) |
| 2025 regional sector median 37.03 | PASS | 37.03 |
| excl Lombardia 38.12 and excl top3 38.51 (2026) | PASS |  |
| 2025 pooled 37.09 / 37.39 / 38.32 | PASS |  |
| region ND direction 13 up 7 down | PASS |  |
| Supplementary Table S9 holds regional distribution summary with min/max/median values | PASS |  |
| API sector ND 45.65-57.49 and group ND 63.98-68.45 | PASS | (45.65, 57.49, 63.98, 68.45) |
| October sector ND 58.34 (2026) and 55.43 (2025); July 24.40 and 23.44 | PASS |  |

## F_table5

| Check | Result | Detail |
|---|---|---|
| Table 5 funnel rows match semestral panel | PASS |  |
| B3 sums to 600840 | PASS |  |
| B4 sums to 1226 | PASS |  |
| B5 positive sums 326963+68743+623=396329 | PASS |  |
| B7 compensated sums 285179+25099+6021+487=316786 | PASS |  |
| compensated shares 90.02/7.92/1.90/0.15 sum 99.99 | PASS |  |
| compensated share 52.72 | PASS |  |
| mean temporary disability 35.17 overall 19.81 no impairment 98.78 with impairment | PASS |  |
| positive fatal 842->623 = -26.01% | PASS |  |
| semestral 2025 +1.21% and fatal -1.84% | PASS |  |
| monthly vs semestral gap 103499 (17.23) and fatal 330 (26.92) | PASS |  |
| monthly share 82.77 and fatal share 73.08; expected 16.67 and 83.33 | PASS |  |
| ESAW panel B rows match panel | PASS |  |
| ESAW 2008-2024 changes -47.79 / -38.21 / -45.59 | PASS |  |
| INAIL2025/ESAW2024 ratios 2.29 and 2.54 | PASS |  |
| Supplementary Table S6 contains full ESAW 2008-2024 series and note | PASS |  |

## G_text

| Check | Result | Detail |
|---|---|---|
| narrative value ytd_change_2026=4.33 found in body | PASS | 4.33 |
| narrative value oct_change=-1.84 found in body | PASS | -1.84 |
| narrative value ytd_diff=21545 found in body | PASS | 21545 |
| narrative value fatal_change=6.14 found in body | PASS | 6.14 |
| narrative value death_rate_2025=180.2 found in body | PASS | 180.2 |
| narrative value death_rate_2026=183.3 found in body | PASS | 183.3 |
| narrative value female_share=36.23 found in body | PASS | 36.23 |
| narrative value oct_overstate=10.66 found in body | PASS | 10.66 |
| narrative value nd_gap=16.51 found in body | PASS | 16.51 |
| headline counts appear in body | PASS |  |
| B1.1 and B1.1.1 category values appear in body | PASS |  |
| Lombardy and API region counts appear in body | PASS |  |
| snapshot decomposition values appear in body | PASS |  |
| lag values appear in body | PASS |  |
| ND core values appear in body (17 of 17) | PASS | 17 |
| ND Gestione I detail values appear in Table 4 | PASS |  |
| funnel values appear in body | PASS |  |
| ESAW values appear in body | PASS |  |
| monthly vs semestral narrative (v0.3: gap only, no completion-rate benchmark) | PASS |  |
| reference 23 (STROBE) cited in Methods | PASS |  |
| 5 E&H self-cites in reference list | PASS |  |

## I_figures

| Check | Result | Detail |
|---|---|---|
| figure legends section present once | PASS |  |
| Figure 1A cited in main text | PASS |  |
| Figure 2A cited in main text | PASS |  |
| Figure 1B cited in main text | PASS |  |
| Figure 2B cited in main text | PASS |  |
| Figure 1C cited in main text | PASS |  |
| Figure 2C cited in main text | PASS |  |
| Figure 1D cited in main text | PASS |  |
| Figure 2D cited in main text | PASS |  |
| Figure 1E cited in main text | PASS |  |
| Figure 2E cited in main text | PASS |  |
| Figure 1 caption present | PASS |  |
| Figure 2 caption present | PASS |  |
| embedded PNG links present | PASS |  |
| figure image files exist | PASS |  |
| Figure1 PNG and TIFF 3900x8520 RGB at 600 dpi | PASS | ((3900, 8520), (600.0, 600.0), (600.0, 600.0)) |
| Figure1 TIFF LZW | PASS |  |
| Figure2 PNG and TIFF 3900x8520 RGB at 600 dpi | PASS | ((3900, 8520), (600.0, 600.0), (600.0, 600.0)) |
| Figure2 TIFF LZW | PASS |  |
| figure manifest dpi 600 and script recorded | PASS |  |
| Figure1 manifest hashes match image and source CSV | PASS |  |
| Figure1 source CSV has 198 rows | PASS | 198 |
| Figure2 manifest hashes match image and source CSV | PASS |  |
| Figure2 source CSV has 156 rows | PASS | 156 |
| independent figure verification passed 55/55 | PASS | 55/55 |
| Figure 1 caption lists panels A-E | PASS |  |
| Figure 2 caption lists panels A-E | PASS |  |
| figure legends contain no author identifiers | PASS |  |
| figure source CSVs and captions referenced in legends | PASS |  |

## H_manifest

| Check | Result | Detail |
|---|---|---|
| manuscript sha256 recorded | PASS | 0ade584b429ef8af |
| 36 frozen sources in stage2 manifest | PASS |  |

## J_v03_revisions

| Check | Result | Detail |
|---|---|---|
| Gestione I monthly sector ND: 2026 Jan 15.94, Oct 43.83; 2025 Oct 39.74 | PASS | (15.94, 43.83, 39.74) |
| Gestione I year 2026 n=409937 and tariff ND=87465 (21.34%) | PASS |  |
| Gestione I monthly ND values appear in body | PASS |  |
| Table 4 note records Gestione I monthly ND and October 2025 value | PASS |  |
| Table S9 note records regional direction 13 up 7 down | PASS |  |
| Abstract 249 words, Key Message 93, main text 3488/3435 within limits | PASS | (249, 93, 3488, 3435) |
| abstract date-field assumption and ND/ratio wording present | PASS |  |
| old over-reaching phrases removed | PASS |  |
| new qualified phrases present | PASS |  |
| date-field condition in Methods and Limitations | PASS |  |
| monthly comparison columns equal 31 Oct 2025 archive block (497341) | PASS |  |
| Table 2 note residual algebra and date-field condition present | PASS |  |
| Supplementary Table S6 note ratio definitions and 2020 female-share outlier note present | PASS |  |
| ESAW 2020 female share 42.05 vs 2019 27.03 and 2023 27.57 from panel | PASS |  |
| STROBE v5 present and header matches v0.5 hash | PASS |  |
| Title Page v0.6 metrics match v0.5 word counts | PASS |  |

## K_v04_revisions

| Check | Result | Detail |
|---|---|---|
| Table 2 note January-August layer sign corrected | PASS |  |
| residual layer arithmetic with corrected direction 292-202=90 and 244-168=76 | PASS |  |
| pending fatal sentence clarified and old ambiguous phrase removed | PASS |  |
| lag sensitivity sentence narrowed | PASS |  |
| published rates promise removed from Methods A6 | PASS |  |
| API period and region coverage justification present in Methods | PASS |  |
| ND pending classification softened with test caveat | PASS |  |
| API ND sentence softened and R1-R8 cross-reference and scope sentence present | PASS |  |
| STROBE v5 header matches v0.5 hash (v0.5 reissue) | PASS |  |
| Title Page v0.6 metrics match v0.5 word counts (v0.5 reissue) | PASS |  |

## K_v05_revisions

| Check | Result | Detail |
|---|---|---|
| editorial letter 2026-12-31 fix: five single-numbered tables, no split tables | PASS |  |
| former Table 3 Panel B moved to Supplementary Table S9 and former Table 4 Panel B covered by Supplementary Table S6 | PASS |  |

