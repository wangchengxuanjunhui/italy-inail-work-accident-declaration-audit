# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.4.md for the Italy INAIL measurement audit (E&H) from v0.3
with Gate B v2 adjudicated fixes (DeepSeek, Qwen, Seed re-reviews)."""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-意大利INAIL月度申报测量审计"
SRC = S3 / "Manuscript_draft_v0.3.md"
DST = S3 / "Manuscript_draft_v0.4.md"

REPS = [
    # --- Table 2 note: January-August layer sign fix (DeepSeek v2 P1-1) ---
    ("The January-August layer is the January-August snapshot increment minus archive records declared in October with accident months January-August.",
     "The January-August layer is archive records declared in October with accident months January-August minus the January-August snapshot increment."),
    # --- Methods A2 layer direction clarity ---
    ("and a January-August layer (cumulative January-August increment between snapshots against records declared in October with accident months January-August).",
     "and a January-August layer (archive records declared in October with accident months January-August minus the cumulative January-August increment between snapshots)."),
    # --- Results: pending fatal wording (DeepSeek v2 P2-1, Qwen v2 P1-2/Seed) ---
    ("Positive fatal cases fell from 842 in 2021 to 623 in 2025 (-26.01%; Figure 2E); the 2025 count includes 23 pending fatal cases.",
     "Positive fatal cases fell from 842 in 2021 to 623 in 2025 (-26.01%; Figure 2E); the 2025 fatal count also included 23 pending cases that may later be recognised, so the positive-fatal decline may be conservative."),
    # --- Results: lag sensitivity sentence narrowed (DeepSeek v2 P2-2) ---
    ("Excluding negative lags and lags above 365 days changed none of these summary values.",
     "Excluding negative lags and lags above 365 days left the median, percentiles and maximum unchanged."),
    # --- Methods A6: remove unpublished-rate promise (DeepSeek v2 P2-4) ---
    ("A6 compared INAIL with Eurostat ESAW non-fatal and fatal counts, severe injuries (D_GE4, four days or more), female shares and published rates for Italy in 2008-2024, and computed the ratio of INAIL 2025 declarations to ESAW 2024 counts as an order-of-magnitude check.",
     "A6 compared INAIL with Eurostat ESAW non-fatal and fatal counts, severe injuries (D_GE4, four days or more) and female shares for Italy in 2008-2024, and computed the ratio of INAIL 2025 declarations to ESAW 2024 counts as an order-of-magnitude check."),
    # --- Methods: API period and region coverage justification (Seed v2 P1-1) ---
    ("six case-level API extracts (3), and three Eurostat ESAW datasets for Italy (4).",
     "six case-level API extracts (3), and three Eurostat ESAW datasets for Italy (4). The API returned data only for October 2026 and October 2025; the six extracts covered Lombardy in both months and Veneto, Campania, Piemonte and Lazio in October 2026, spanning northern, central and southern Italy."),
    # --- Discussion: drop redundant opening sentence of ND paragraph ---
    ("The ND results show how missing classification is interpreted. The overall case-level tariff ND share (37.85%) and the table-level share (21.34%) differ by 16.51 percentage points, which would suggest poor industry coding if compared directly.",
     "The overall case-level tariff ND share (37.85%) and table-level share (21.34%) differ by 16.51 percentage points, which would suggest poor industry coding if compared directly."),
    # --- Discussion: soften pending classification with test caveat (Qwen v2 P1-2, Seed v2 P1-2) ---
    ("The regional spread (25.34% to 48.25%) and the October peak (58.34%) are consistent with pending classification, and the rise within Gestione I from 15.94% in January to 43.83% in October shows that composition alone does not explain the peak.",
     "The regional spread (25.34% to 48.25%) and the October peak (58.34%) may reflect pending classification, and the rise within Gestione I from 15.94% in January to 43.83% in October shows that composition alone does not explain the peak, although ND status was not cross-tabulated with pending cases."),
    # --- Discussion: API ND sentence softened (DeepSeek v2 P2-5) ---
    ("and API sector missingness from 45.65% to 57.49% is interpretable only within the management branch and with allowance for the extraction month (3,14).",
     "and API sector missingness from 45.65% to 57.49% should likewise be read with the management branch and extraction month in mind (3,14)."),
    # --- Discussion: R1-R8 cross-reference (DeepSeek v2 P2-3) ---
    ("A7 ran eight sensitivity analyses: two-path backfill estimation (R1), regional stratification (R2), denominator definitions (R3), replication across years (R4), the external ESAW comparison (R5), exclusion of date anomalies (R6), monthly tables against case-level filing months (R7) and deaths in monthly against semestral tables (R8).",
     "A7 ran eight sensitivity analyses: two-path backfill estimation (R1), regional stratification (R2), denominator definitions (R3), replication across years (R4), the external ESAW comparison (R5), exclusion of date anomalies (R6), monthly tables against case-level filing months (R7) and deaths in monthly against semestral tables (R8), reported in the corresponding Results sections."),
    # --- Discussion: scope framing for E&H readership (Qwen v2 P1-1) ---
    ("Reporting ND shares with their denominator, separating declarations from recognised and compensated cases and stating the release and date field used would make comparisons across months and countries interpretable.",
     "Reporting ND shares with their denominator, separating declarations from recognised and compensated cases and stating the release and date field used would make comparisons across months and countries interpretable. The same checks apply to other administrative injury series published as cumulative snapshots."),
    # --- Compression trims to stay within 3,500 words ---
    ("In this audit, four findings stand out.", "Four findings stand out."),
    ("The validation of death registration for near-real-time mortality tracking (16) is the closest parallel to our lag analysis:",
     "The validation of death registration for near-real-time mortality tracking (16) is the closest parallel:"),
    ("Third, case-level records show right-truncated reporting delays (median 2 days, 90th percentile 6 days, maximum lag shrinking from 296 to 28 days).",
     "Third, records show right-truncated reporting delays (median 2 days, 90th percentile 6 days, maximum lag 296 to 28 days)."),
    ("Only two extraction years (2025 and 2026, each January-October) and one semestral year for most funnel items were available, the API covers five regions in October 2026 and Lombardy in October 2025, and no exposure denominators (hours or employment) are published in the monthly tables, so we make no rate or causal claims.",
     "Only two extraction years (January-October 2025 and 2026) and one semestral year for most funnel items were available, the API covers five regions in October 2026 and Lombardy in October 2025, and no exposure denominators are published in the monthly tables, so we make no rate or causal claims."),
    ("the Lombardy table against B1.2, the API counts and mode, sex and death distributions against the regional archives, and monthly sums against B1, B1.4 and B2.",
     "the Lombardy table, API counts and mode, sex and death distributions against the archives, and monthly sums against B1, B1.4 and B2."),
    ("with a median of 2 days, a 90th percentile of 6 days and a 99th percentile of 22 days (Table 2, panel B).",
     "median 2 days, 90th percentile 6 days, 99th percentile 22 days (Table 2, panel B)."),
    ("while the median stayed at 2 days and the 90th percentile at 5 to 6 days (Figure 1D).",
     "while the median stayed at 2 days and P90 at 5 to 6 days (Figure 1D)."),
    ("and death registration was validated for near-real-time mortality tracking (16).",
     "and death registration was validated for near-real-time tracking (16)."),
    ("The same checks apply to other administrative injury series published as cumulative snapshots.",
     "The same checks apply to other administrative injury series."),
    ("Italian studies that use INAIL records would benefit from these distinctions.",
     "Italian studies using INAIL records would benefit from these distinctions."),
    ("That gap is a property of the recording system, and its size depends on the reference series being stable, which this audit describes.",
     "That gap is a property of the recording system and depends on a stable reference series, which this audit describes."),
    ("These findings extend a literature that has mostly treated administrative injury statistics as given.",
     "These findings extend a literature that mostly treats administrative injury statistics as given."),
    ("1,016,227 regional records reproduced all 80 regional cells and the insurance tables closed to the last unit.",
     "1,016,227 regional records reproduced all 80 regional cells and the insurance tables closed."),
    ("and the two backfill estimates differed by two layers.",
     "with the two backfill estimates differing by two layers."),
    ("By accident month, the maximum lag shrank from 296 days for January 2026 to 28 days for October 2026, and from 293 to 30 days in 2025,",
     "By accident month, the maximum lag shrank from 296 days for January 2026 to 28 in October 2026, and from 293 to 30 days in 2025,"),
    ("these gaps combine the missing November-December months with cases recorded later and are not like-for-like completion rates.",
     "these gaps combine missing November-December months with later-recorded cases and are not like-for-like completion rates."),
    ("The January-October 2025 cumulative (497,341) was 103,499 below the full-year 2025 semestral total (17.23%),",
     "The January-October 2025 cumulative (497,341) was 103,499 below the full-year semestral total (17.23%),"),
    ("Table B1.1 groups cases into three management branches (Industria e Servizi, Agricoltura and Per conto dello Stato), and B1.1.1 divides Industria e Servizi into five tariff categories including Non determinata.",
     "B1.1 groups cases into three management branches (Industria e Servizi, Agricoltura and Per conto dello Stato), and B1.1.1 divides Industria e Servizi into five tariff categories including Non determinata."),
    ("Table B4 gives the status of fatal cases, B5 the impairment grades,",
     "B4 gives the status of fatal cases, B5 the impairment grades,"),
    ("the six extracts covered Lombardy in both months and Veneto, Campania, Piemonte and Lazio in October 2026, spanning northern, central and southern Italy.",
     "the six extracts covered Lombardy in both months and Veneto, Campania, Piemonte and Lazio in 2026, spanning northern, central and southern Italy."),
    ("and computed the ratio of INAIL 2025 declarations to ESAW 2024 counts as an order-of-magnitude check.",
     "and computed the INAIL 2025 to ESAW 2024 count ratios as an order-of-magnitude check."),
    ("Nationwide temperature studies relied on daily injury series (17,18), the Infor.Mo surveillance describes fatal accidents (19), and analyses of compensation inequalities (20) or regional patterns (22) read the published counts as final.",
     "Nationwide temperature studies relied on daily injury series (17,18), Infor.Mo surveillance describes fatal accidents (19), and analyses of compensation inequalities (20) or regional patterns (22) read published counts as final."),
    ("For producers and users, several implications follow.", "Several implications follow."),
    ("rest on different definitions and years and measure an order of magnitude rather than an incidence difference.",
     "rest on different definitions and years and measure an order of magnitude, not an incidence difference."),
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
