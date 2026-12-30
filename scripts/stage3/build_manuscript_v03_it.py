# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.3.md for the Italy INAIL measurement audit (E&H Original Article)
from Manuscript_draft_v0.2.md with Gate B v1 adjudicated fixes (DeepSeek, Qwen, Ling reviews)."""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-意大利INAIL月度申报测量审计"
SRC = S3 / "Manuscript_draft_v0.2.md"
DST = S3 / "Manuscript_draft_v0.3.md"

REPS = [
    # --- Abstract ---
    ("Of the 61,007 increase over the September snapshot, 5,877 (9.63%) backfilled January-September, and the archive backfill of 6,064 exceeded this by 187.",
     "Of the 61,007 increase over the September snapshot, 5,877 (9.63%) backfilled January-September; archive backfill (6,064) exceeded this by 187 under an assumed date-field equivalence."),
    ("The tariff ND share of 37.85% equalled the table-level 21.34% only within Gestione I.",
     "The overall case-level tariff ND share (37.85%) matched the table-level share (21.34%) only when restricted to Gestione I."),
    ("INAIL 2025 declarations were 2.29 times ESAW 2024 non-fatal accidents.",
     "INAIL 2025 declarations were 2.29 times ESAW 2024 non-fatal accidents, an order-of-magnitude comparison rather than an incidence ratio."),
    # --- Key Message ---
    ("Analysts should state the denominator, separate declarations from recognised and compensated cases, and treat the monthly release as a provisional indicator.",
     "Analysts should state the denominator, separate declarations from recognised and compensated cases, and treat the monthly release as a provisional indicator. The archive reconciliation assumes that denunciation and protocol dates are the same field."),
    # --- Methods / Definitions ---
    ("We report each value under its source label and could not confirm with INAIL whether the two terms denote the same field.",
     "We report each value under its source label and could not confirm with INAIL whether the two terms denote the same field; comparisons with archive records or the API assume the two fields are equivalent, whereas the snapshot identity in Table 2 Panel A does not depend on this."),
    # --- Methods / A2 ---
    ("and a January-August layer (cumulative January-August increment between snapshots against records declared in October with accident months January-August).",
     "and a January-August layer (cumulative January-August increment between snapshots against records declared in October with accident months January-August). Because the archive backfill is partitioned by accident month, the residual equals the September layer plus the January-August layer."),
    # --- Methods / A4 ---
    ("against the B1.1.1 Non determinata share, by region and in the five API extracts, and after excluding Lombardy and the three largest regions.",
     "against the B1.1.1 Non determinata share, by region, by accident month within Gestione I, and in the five API extracts."),
    # --- Methods / semestral definitions compression ---
    ("The semestral tables count declarations with data di protocollo not later than 31 October 2026 by year of occurrence (2). Since October 2017, all employers and intermediaries have had a statutory obligation to notify accidents for statistical purposes, with one day of absence as the threshold.",
     "The semestral tables count declarations with data di protocollo by 31 October 2026 by year of occurrence (2). Since October 2017, employers and intermediaries have had a statutory duty to notify accidents for statistical purposes with a one-day absence threshold."),
    # --- Introduction compression ---
    ("We therefore audited 36 frozen public files covering the 2025 and 2026 monthly extracts, the 2021-2025 semestral tables and the 2008-2024 ESAW series, asking whether the files close, how two snapshots decompose into new and backfilled cases, what reporting lags and right truncation look like at record level, how non-determinate (ND) shares depend on the denominator, and how declarations, recognised and compensated cases relate to each other and to ESAW.",
     "We therefore audited 36 frozen public files covering the 2025 and 2026 monthly extracts, the 2021-2025 semestral tables and the 2008-2024 ESAW series, asking whether the files close, how two snapshots decompose into new and backfilled cases, what reporting lags and right truncation look like, how non-determinate (ND) shares depend on the denominator, and how declarations, recognised and compensated cases relate to ESAW."),
    # --- Results / snapshot residual + date-field condition ---
    ("The residual decomposed exactly into a September layer of 97 (2026) and 91 (2025) and a January-August layer of 90 and 76. The September layer came from the September single-month figures: the September snapshot reported 48,874 for September 2026 and the archives 48,777 (47,332 against 47,241 in 2025).",
     "Under the assumed equivalence of the two date fields, the residual decomposed exactly into a September layer of 97 (2026) and 91 (2025) and a January-August layer of 90 and 76. The September layer reflects the September single-month figures: 48,874 in the September snapshot against 48,777 in the archives (2025: 47,332 against 47,241)."),
    # --- Results / ND Gestione I monthly peak ---
    ("196,414 = 87,465 + 87,569 + 21,380, and 184,465 = 79,519 + 83,310 + 21,636 in 2025 (Figure 2A).",
     "196,414 = 87,465 + 87,569 + 21,380, and 184,465 = 79,519 + 83,310 + 21,636 in 2025 (Figure 2A). Within Gestione I, the 2026 accident-month sector ND share rose from 15.94% in January to 43.83% in October, so the October peak was not solely a composition effect."),
    # --- Results / positive fatal caveat ---
    ("Positive fatal cases fell from 842 in 2021 to 623 in 2025 (-26.01%; Figure 2E).",
     "Positive fatal cases fell from 842 in 2021 to 623 in 2025 (-26.01%; Figure 2E); the 2025 count includes 23 pending fatal cases."),
    # --- Results / monthly-semestral gap ---
    ("The January-October 2025 cumulative (497,341) was 103,499 below the full-year 2025 semestral total (17.23%), against the 16.67% expected if December contributed one sixth, and covered 82.77% of the annual total rather than 83.33%. For fatal cases the gap was 330 (896 against 1,226, 26.92%), and the monthly share was 73.08%.",
     "The January-October 2025 cumulative (497,341) was 103,499 below the full-year 2025 semestral total (17.23%), and the fatal count (896) was 330 below (26.92%; January-October share 73.08%). Because the 2025 monthly columns match the 31 October 2025 archive block whereas the semestral table is as of 31 October 2026, these gaps combine the missing November-December months with cases recorded later and are not like-for-like completion rates."),
    # --- Results / ESAW ratio definitions and 2020 female share ---
    ("The female share rose from 22.54% in 2008 to 27.69% in 2024 and was 42.05% in 2020. The ratio of INAIL 2025 declarations to ESAW 2024 non-fatal accidents was 2.29, and for fatal cases 2.54.",
     "The female share rose from 22.54% in 2008 to 27.69% in 2024 (the 2020 value of 42.05% is an outlier; Table 4). The ratio of INAIL 2025 declarations to ESAW 2024 non-fatal recorded accidents was 2.29, and for fatal cases 2.54; the sources differ in year and counting rules, so these are order-of-magnitude comparisons, not incidence ratios."),
    # --- Results / reporting lag paragraph compression ---
    ("By accident month, the maximum lag shrank from 296 days for January 2026 to 28 days for October 2026, and from 293 to 30 days in 2025, while the median stayed at 2 days and the 90th percentile at 5 to 6 days (Figure 1D). Late declarations ranged from 8.12% to 11.79% in January-September 2026 and were 0.00% in October by definition (Figure 1E). August, the lowest month in both years (34,587 cases in 2025 and 36,780 in 2026), had the highest late share in 2025 (13.16%) and 11.16% in 2026. Across regions the median lag was 1 to 3 days and the 90th percentile 4 to 7 days. API extracts showed medians of 1 to 3 days and maximum lags of 23 to 30 days.",
     "By accident month, the maximum lag shrank from 296 days for January 2026 to 28 days for October 2026, and from 293 to 30 days in 2025, while the median stayed at 2 days and the 90th percentile at 5 to 6 days (Figure 1D). Late declarations ranged from 8.12% to 11.79% in January-September 2026 and were 0.00% in October by definition (Figure 1E). August, the lowest month in both years (34,587 in 2025 and 36,780 in 2026), had the highest late share in 2025 (13.16%) and 11.16% in 2026. Regional median lags were 1 to 3 days (90th percentile 4 to 7), and API extracts showed medians of 1 to 3 days and maximum lags of 23 to 30 days."),
    # --- Results / closure paragraph compression ---
    ("The 20 regional archives contained 1,016,227 records, 497,341 for the 31 October 2025 extract and 518,886 for 31 October 2026, and reproduced all 80 cells of table B1.2 with no mismatch. The Lombardy regional table reproduced the four Lombardy columns of B1.2 (10,982, 10,663, 91,719 and 96,802), and the five API extracts matched the corresponding regional rows (Lombardy 10,663, Veneto 6,534, Campania 1,862, Piemonte 4,251 and Lazio 4,223 in October 2026, and 10,982 in October 2025). Mode, sex and death counts matched the archives. All national tables closed internally: Industria e Servizi (409,937), Agricoltura (21,380) and Per conto dello Stato (87,569) summed to 518,886, and the five tariff categories (118,760, 33,870, 130,476, 39,366 and 87,465) summed to 409,937.",
     "The 20 regional archives contained 1,016,227 records (497,341 for 31 October 2025 and 518,886 for 31 October 2026) and reproduced all 80 cells of table B1.2 with no mismatch. The Lombardy table reproduced the four Lombardy columns of B1.2 (10,982, 10,663, 91,719, 96,802), and the five API extracts matched the corresponding rows (Lombardy 10,663, Veneto 6,534, Campania 1,862, Piemonte 4,251, Lazio 4,223 in October 2026; 10,982 in October 2025). Mode, sex and deaths matched the archives. All national tables closed: Industria e Servizi (409,937), Agricoltura (21,380) and Per conto dello Stato (87,569) sum to 518,886, and the five tariff categories (118,760, 33,870, 130,476, 39,366, 87,465) sum to 409,937."),
    # --- Results / regional ND compression ---
    ("The regional median sector share was 37.71% (37.03% in 2025), 38.12% after excluding Lombardy and 38.51% after excluding Lombardy, Emilia Romagna and Veneto, and rose in 13 regions and fell in 7 (Figure 2B).",
     "The regional median sector share was 37.71% (37.03% in 2025), 38.12% excluding Lombardy and 38.51% excluding the three largest regions, and rose in 13 regions and fell in 7 (Figure 2B)."),
    # --- Methods / study design compression ---
    ("The data are de-identified public statistics and no human participants were involved, so ethics approval was not required.",
     "The de-identified public statistics involved no human participants, so ethics approval was not required."),
    # --- Discussion ---
    ("First, the national monthly tables, the 20 regional archives, the Lombardy table, the five API extracts and the semestral tables are internally consistent:",
     "First, the national, regional, Lombardy, API and semestral files are internally consistent:"),
    ("Second, the monthly cumulative series is a chain of revised snapshots rather than an additivity chain: about one in ten cases added between the September and October snapshots was backfilled, and the difference between the two backfill estimates decomposed exactly into a September layer and a January-August layer.",
     "Second, the monthly cumulative series is a chain of revised snapshots rather than an additivity chain: about one in ten cases added between the September and October snapshots was backfilled, and the two backfill estimates differed by two layers."),
    ("Third, case-level records show short but right-truncated reporting delays, with a median of 2 days, a 90th percentile of 6 days and a maximum lag shrinking from 296 to 28 days.",
     "Third, case-level records show right-truncated reporting delays (median 2 days, 90th percentile 6 days, maximum lag shrinking from 296 to 28 days)."),
    ("In 2025, 65.96% of declarations were recognised and 52.72% compensated, and INAIL 2025 declarations were 2.29 times the ESAW 2024 non-fatal count.",
     "In 2025, 65.96% of declarations were recognised and 52.72% compensated."),
    ("Studies from the Republic of Korea used national hospital discharge data to estimate trends in occupational injury hospitalisations (13), a workers' compensation cohort linked to health insurance to profile compensation data (15), and an injury survey resource to document coverage and fields (14).",
     "Korean studies used national hospital discharge data for occupational injury hospitalisation trends (13), a workers' compensation cohort linked to health insurance (15), and an injury survey resource documenting coverage and fields (14)."),
    ("Most declarations arrive within days, but the tail and the revisions imply that the latest accident month is incomplete by construction, and differencing two cumulative snapshots attributes the 5,877 backfilled cases to October, overstating that month by 10.66%.",
     "Most declarations arrive within days, but the tail and the revisions imply that the latest accident month is incomplete by construction, and reading the difference between two cumulative snapshots as October's count would attribute the 5,877 backfilled cases to October and overstate that month by 10.66%."),
    ("The difference comes from the 87,569 declarations in Gestione S and 21,380 in Gestione A, all coded ND, which the national table reports outside Industria e Servizi. The regional spread (25.34% to 48.25%) and the October peak (58.34%) are consistent with pending classification. An ND share without its denominator confuses managerial categories with data quality, and API sector missingness of 45.65% to 57.49% is interpretable only within the management branch and with allowance for the extraction month (3,14).",
     "The difference comes from the 87,569 declarations in Gestione S and 21,380 in Gestione A, all published as ND in all three fields, which the national table reports outside Industria e Servizi. The regional spread (25.34% to 48.25%) and the October peak (58.34%) are consistent with pending classification, and the rise within Gestione I from 15.94% in January to 43.83% in October shows that composition alone does not explain the peak. An ND share without its denominator confuses managerial categories with data quality, and API sector missingness from 45.65% to 57.49% is interpretable only within the management branch and with allowance for the extraction month (3,14)."),
    ("Ekimci Deniz et al. showed that a change in reporting law shifted recorded injuries in Türkiye (7), Sabbath et al. showed that administrative records can undercount injuries unevenly across worker groups (8), and Min et al. related self-reported injuries to safety climate (12). Even without a legal change, revisions, truncation and denominator choices move the published figures from month to month.",
     "Ekimci Deniz et al. showed that a reporting-law change shifted recorded injuries in Türkiye (7), Sabbath et al. that administrative records can undercount injuries unevenly across worker groups (8), and Min et al. related self-reported injuries to safety climate (12). Revisions, truncation and denominator choices move the published figures from month to month."),
    ("None can be blamed for treating the series as available, since no audit existed.",
     "None can be blamed for treating the series as available, since no such audit was identified in the databases searched."),
    ("The gap between the monthly and semestral 2025 totals (103,499, 17.23%) and the larger fatal gap (330, 26.92%) show that the two releases answer different questions: a timely indicator against an occurrence-year assessment.",
     "The monthly-semestral gaps in 2025 (103,499, 17.23%; fatal 330, 26.92%) reflect different release vintages and questions: a timely indicator against an occurrence-year assessment."),
    ("Users should not difference cumulative monthly figures, should treat the last months as provisional, should report the management branch when citing ND shares, and should present the funnel from declaration to recognition and compensation.",
     "Users should not read the difference between consecutive cumulative snapshots as the current month's count without allowing for backfill, should treat recent months as provisional, and should report the management branch and the declaration-to-compensation funnel."),
    ("The ratios of INAIL 2025 declarations to ESAW 2024 non-fatal accidents (2.29) and fatal cases (2.54) rest on different definitions and years and measure an order of magnitude rather than an incidence difference.",
     "The ratios (2.29 non-fatal, 2.54 fatal) rest on different definitions and years and measure an order of magnitude rather than an incidence difference."),
    ("We could not confirm with INAIL whether data di denuncia and data di protocollo are the same field, and the reasons for the ND values, the September difference and the January-August difference were not confirmed. Our search covered four indexes but not CNKI, Scopus, Web of Science or Embase.",
     "We could not confirm with INAIL whether data di denuncia and data di protocollo are the same field, so archive lag and backfill comparisons are conditional on that equivalence; the snapshot identity does not depend on it. The 2025 monthly columns match the 31 October 2025 archive block, so the monthly-semestral gap is not a like-for-like completion rate. The reasons for the ND values and the September and January-August differences were not confirmed. Our search covered four indexes but not CNKI, Scopus, Web of Science or Embase."),
    ("Only two extraction years (2025 and 2026, each January-October) and one semestral year for most funnel items were available, the API covers five regions for October 2026 and one region for October 2025, and no exposure denominators (hours or employment) are published in the monthly tables, so we make no rate or causal claims.",
     "Only two extraction years (2025 and 2026, each January-October) and one semestral year for most funnel items were available, the API covers five regions in October 2026 and Lombardy in October 2025, and no exposure denominators (hours or employment) are published in the monthly tables, so we make no rate or causal claims."),
    ("Other work examined inequalities in occupational disease recognition (20), commented on the post-pandemic recovery (21), and applied machine learning to open data (22).",
     "Other work examined inequalities in occupational disease recognition (20), the post-pandemic recovery (21), and machine learning on open data (22)."),
    ("That gap is a property of the recording system, and its size depends on the reference series being stable. This audit describes properties of the recorded series that set the reference.",
     "That gap is a property of the recording system, and its size depends on the reference series being stable, which this audit describes."),
    ("the sources differ in year and counting rules, so these are order-of-magnitude comparisons, not incidence ratios.",
     "years and counting rules differ, so these are order-of-magnitude comparisons, not incidence ratios."),
    ("would attribute the 5,877 backfilled cases to October and overstate that month by 10.66%.",
     "would attribute the 5,877 backfilled cases to October and overstate it by 10.66%."),
    ("In the monthly tables, a single-month figure counts declarations with accident date in that month and declaration by the end of the month",
     "In the monthly tables, a single-month figure counts declarations with accident date in that month and declaration by month end"),
    ("The four macro-areas and 20 regions summed to the total, with no ND region.",
     "Macro-areas and regions summed to the total, with no ND region."),
    # --- Table 3 note: Gestione I monthly ND ---
    ("The sector ND share rose in 13 regions and fell in 7 between 2025 and 2026.",
     "The sector ND share rose in 13 regions and fell in 7 between 2025 and 2026. Within Gestione I, the accident-month sector ND share in 2026 rose from 15.94% in January to 43.83% in October (October 2025: 39.74%)."),
    # --- Table 2 note ---
    ("Panel B: lag is the protocol date minus the accident date in days.",
     "Because the archive backfill is partitioned by accident month, the residual equals the September layer plus the January-August layer; the archive comparison treats the protocol month as the filing month and is conditional on the assumed equivalence of the two date fields. Panel B: lag is the protocol date minus the accident date in days."),
    # --- Table 4 note ---
    ("The ratio of INAIL 2025 declarations to ESAW 2024 non-fatal accidents is 2.29, and for fatal cases 2.54. Full annual series are in Supplementary Table S5.",
     "The ratio of INAIL 2025 declarations (all declarations, including commuting accidents and statistical notifications) to ESAW 2024 non-fatal recorded accidents is 2.29, and for fatal cases 2.54; the sources differ in reference year and counting rules, so the ratios are order-of-magnitude comparisons rather than incidence ratios. The 2020 female share of 42.05% is an outlier relative to 27.03% in 2019 and 27.57% in 2023 and is reported as published. Full annual series are in Supplementary Table S5."),
]


def word_counts(md: str):
    abs_pos = md.index("## Abstract")
    intro_pos = md.index("## Introduction")
    abstract = md[abs_pos:intro_pos]
    abs_text = " ".join(re.findall(r"^\*\*(?:Objectives|Methods|Results|Conclusions)\*\*\s*(.+)$", abstract, re.M))
    km = re.search(r"## Key Message\s*\n(.*?)\n## Introduction", md, re.S)
    m = re.search(r"## Introduction\b(.*?)\n## Acknowledgements\b", md, re.S)
    seg = m.group(1)
    no_head = re.sub(r"(?m)^#{1,4} .*$", "", seg)
    return len(abs_text.split()), len(km.group(1).split()), len(seg.split()), len(no_head.split())


def main():
    write = "--write" in sys.argv
    md = SRC.read_text(encoding="utf-8")
    md2 = md
    for a, b in REPS:
        c = md2.count(a)
        assert c == 1, (c, a[:70])
        md2 = md2.replace(a, b)
    aw, kw, bw, bwn = word_counts(md2)
    print("abstract", aw, "key_message", kw, "main_incl", bw, "main_excl", bwn, "lines", len(md2.splitlines()))
    assert aw <= 250 and kw <= 100 and bw <= 3500 and bwn <= 3500, (aw, kw, bw, bwn)
    if write:
        DST.write_text(md2, encoding="utf-8", newline="\n")
        print("wrote", DST, "bytes", DST.stat().st_size, "sha256", hashlib.sha256(DST.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
