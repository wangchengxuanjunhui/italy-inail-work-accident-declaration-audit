# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.2 from v0.1: add Figure 1 and Figure 2 panel
citations in the text and a Figure legends section with the two captions
and embedded PNG links.

Reads v0.1 and figures/figure_captions.md; writes v0.2 only. Does not touch v0.1.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-意大利INAIL月度申报测量审计"
V01 = S3 / "Manuscript_draft_v0.1.md"
V02 = S3 / "Manuscript_draft_v0.2.md"
CAP = S3 / "figures" / "figure_captions.md"

text = V01.read_text(encoding="utf-8")
cap_text = CAP.read_text(encoding="utf-8")

edits = [
    (
        "Declarations in January-October 2026 were 518,886 against 497,341 in 2025 (+21,545, +4.33%) (Table 1), and 55,130 in October 2026 against 56,161 in October 2025 (-1.84%).",
        "Declarations in January-October 2026 were 518,886 against 497,341 in 2025 (+21,545, +4.33%) (Table 1, Figure 1A), and 55,130 in October 2026 against 56,161 in October 2025 (-1.84%).",
    ),
    (
        "The identity held exactly: 457,879 + 55,130 + 5,877 = 518,886 and 435,883 + 56,161 + 5,297 = 497,341.",
        "The identity held exactly: 457,879 + 55,130 + 5,877 = 518,886 and 435,883 + 56,161 + 5,297 = 497,341 (Figure 1B).",
    ),
    (
        "with archive records accidentally in January-August and declared in October (292 and 244).",
        "with archive records accidentally in January-August and declared in October (292 and 244; Figure 1C).",
    ),
    (
        "while the median stayed at 2 days and the 90th percentile at 5 to 6 days. Late declarations ranged from 8.12% to 11.79% in January-September 2026 and were 0.00% in October by definition.",
        "while the median stayed at 2 days and the 90th percentile at 5 to 6 days (Figure 1D). Late declarations ranged from 8.12% to 11.79% in January-September 2026 and were 0.00% in October by definition (Figure 1E).",
    ),
    (
        "and 184,465 = 79,519 + 83,310 + 21,636 in 2025.",
        "and 184,465 = 79,519 + 83,310 + 21,636 in 2025 (Figure 2A).",
    ),
    (
        "and rose in 13 regions and fell in 7.",
        "and rose in 13 regions and fell in 7 (Figure 2B).",
    ),
    (
        "85,904 (14.30%) were negative and 16,692 (2.78%) pending.",
        "85,904 (14.30%) were negative and 16,692 (2.78%) pending (Figure 2C).",
    ),
    (
        "Positive fatal cases fell from 842 in 2021 to 623 in 2025 (-26.01%).",
        "Positive fatal cases fell from 842 in 2021 to 623 in 2025 (-26.01%; Figure 2E).",
    ),
    (
        "with severe injuries falling from 399,689 to 217,466 (-45.59%) (Table 4, panel B).",
        "with severe injuries falling from 399,689 to 217,466 (-45.59%) (Table 4, panel B; Figure 2D).",
    ),
]
for old, new in edits:
    n = text.count(old)
    assert n == 1, (old[:90], n)
    text = text.replace(old, new)

cap_body = cap_text.split("# Figure captions", 1)[1].strip()
cap_paras = [p.strip() for p in cap_body.split("\n\n") if p.strip()]
assert len(cap_paras) == 2, len(cap_paras)
assert cap_paras[0].startswith("**Figure 1.") and cap_paras[1].startswith("**Figure 2.")
f1 = "Figure1_Italy_revisions_lags_truncation.png"
f2 = "Figure2_Italy_nd_funnel_esaw.png"
assert (S3 / "figures" / f1).exists() and (S3 / "figures" / f2).exists()
legends = (
    "\n\n### Figure legends\n\n"
    f"{cap_paras[0]}\n\n![Figure 1](figures/{f1})\n\n"
    f"{cap_paras[1]}\n\n![Figure 2](figures/{f2})\n"
)
text = text.rstrip("\n") + legends
V02.write_text(text, encoding="utf-8", newline="\n")

lines = text.splitlines()
print("wrote", V02)
print("bytes", V02.stat().st_size, "lines", len(lines), "sha256", hashlib.sha256(V02.read_bytes()).hexdigest())

mi = text.index("## Introduction")
mdecl = text.index("## Acknowledgements")
body_wo = len(re.findall(r"\S+", "\n".join(l for l in text[mi:mdecl].splitlines() if not l.startswith("#"))))
body_in = len(re.findall(r"\S+", text[mi:mdecl]))
m = re.search(r"## Abstract\n(.*?)\n## Introduction", text, re.S)
abs_txt = m.group(1).split("**Key words:**")[0]
abs_words = len(re.findall(r"\S+", abs_txt))
km = re.search(r"## Key Message\n(.*?)\n## Introduction", text, re.S)
km_words = len(re.findall(r"\S+", km.group(1)))
print("abstract_words", abs_words, "key_message_words", km_words, "body_words", body_wo, "incl_headings_words", body_in)
print("tables", len(re.findall(r"^### Table \d+\.", text, re.M)))
print("figure_legends", "### Figure legends" in text, "fig1_caption", "**Figure 1." in text, "fig2_caption", "**Figure 2." in text)
for i, l in enumerate(lines, 1):
    if l.startswith("### Figure") or l.startswith("![Figure"):
        print(f"{i}: {l[:100]}")
for i, l in enumerate(lines, 1):
    if "Figure 1" in l or "Figure 2" in l:
        if not l.startswith("**Figure"):
            print(f"cite {i}: {l[:160]}")
assert body_in <= 3500, body_in
assert abs_words <= 250, abs_words
assert km_words <= 100, km_words
