# -*- coding: utf-8 -*-
"""Build Title_Page_EH_v0.3.md from v0.2 for Manuscript_draft_v0.3.md (word counts and STROBE v3)."""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-意大利INAIL月度申报测量审计"
V02 = S3 / "Title_Page_EH_v0.2.md"
OUT = S3 / "Title_Page_EH_v0.3.md"

t = V02.read_text(encoding="utf-8")
old = ("**Manuscript metrics:** Structured abstract 235 words (limit 250), Key Message 80 words (limit 100), "
       "5 MeSH keywords (limit 3-6), 4 tables and 2 figures (combined limit 7), 23 references (limit 50), "
       "main text 3,422 words including section headings (limit 3,500, excluding abstract, tables, figures and "
       "references), and Supplementary Tables S1-S7 with an English STROBE checklist. Figures 1-2 are supplied "
       "separately as 600 dpi TIFF and PNG files with a separate captions file.")
new = ("**Manuscript metrics:** Structured abstract 249 words (limit 250), Key Message 93 words (limit 100), "
       "5 MeSH keywords (limit 3-6), 4 tables and 2 figures (combined limit 7), 23 references (limit 50), "
       "main text 3,487 words including section headings (limit 3,500, excluding abstract, tables, figures and "
       "references), and Supplementary Tables S1-S7 with an English STROBE checklist. Figures 1-2 are supplied "
       "separately as 600 dpi TIFF and PNG files with a separate captions file.")
assert t.count(old) == 1
t = t.replace(old, new)
assert t.count("STROBE_checklist_en_v2_Italy.md") == 1
t = t.replace("STROBE_checklist_en_v2_Italy.md", "STROBE_checklist_en_v3_Italy.md")
OUT.write_text(t, encoding="utf-8", newline="\n")
print("wrote", OUT, "bytes", OUT.stat().st_size, "sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())
