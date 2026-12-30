# -*- coding: utf-8 -*-
"""Build Title_Page_EH_v0.2.md from v0.1: update metrics after the Figure 1-2
legend section was added to the manuscript (v0.2)."""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-意大利INAIL月度申报测量审计"
V01 = S3 / "Title_Page_EH_v0.1.md"
V02 = S3 / "Title_Page_EH_v0.2.md"

t = V01.read_text(encoding="utf-8")
old_metrics = (
    "**Manuscript metrics:** Structured abstract 235 words (limit 250), Key Message 80 words (limit 100), "
    "5 MeSH keywords (limit 3-6), 4 tables and 2 planned figures (combined limit 7), 23 references (limit 50), "
    "main text 3,402 words including section headings (limit 3,500, excluding abstract, tables, figures and "
    "references), and Supplementary Tables S1-S7 with an English STROBE checklist. Figures are prepared "
    "separately at a minimum of 600 dpi."
)
new_metrics = (
    "**Manuscript metrics:** Structured abstract 235 words (limit 250), Key Message 80 words (limit 100), "
    "5 MeSH keywords (limit 3-6), 4 tables and 2 figures (combined limit 7), 23 references (limit 50), "
    "main text 3,422 words including section headings (limit 3,500, excluding abstract, tables, figures and "
    "references), and Supplementary Tables S1-S7 with an English STROBE checklist. Figures 1-2 are supplied "
    "separately as 600 dpi TIFF and PNG files with a separate captions file."
)
assert t.count(old_metrics) == 1
t = t.replace(old_metrics, new_metrics)
assert t.count("STROBE_checklist_en_v1_Italy.md") == 1
t = t.replace("STROBE_checklist_en_v1_Italy.md", "STROBE_checklist_en_v2_Italy.md")
V02.write_text(t, encoding="utf-8", newline="\n")
print("wrote", V02, "bytes", V02.stat().st_size, "sha256", hashlib.sha256(V02.read_bytes()).hexdigest())
