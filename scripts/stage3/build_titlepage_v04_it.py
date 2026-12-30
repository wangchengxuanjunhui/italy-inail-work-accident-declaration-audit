# -*- coding: utf-8 -*-
"""Build Title_Page_EH_v0.4.md from v0.3 for Manuscript_draft_v0.4.md (word counts and STROBE v4)."""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-意大利INAIL月度申报测量审计"
V03 = S3 / "Title_Page_EH_v0.3.md"
OUT = S3 / "Title_Page_EH_v0.4.md"

t = V03.read_text(encoding="utf-8")
old = "main text 3,487 words including section headings"
new = "main text 3,493 words including section headings"
assert t.count(old) == 1
t = t.replace(old, new)
assert t.count("STROBE_checklist_en_v3_Italy.md") == 1
t = t.replace("STROBE_checklist_en_v3_Italy.md", "STROBE_checklist_en_v4_Italy.md")
OUT.write_text(t, encoding="utf-8", newline="\n")
print("wrote", OUT, "bytes", OUT.stat().st_size, "sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())
