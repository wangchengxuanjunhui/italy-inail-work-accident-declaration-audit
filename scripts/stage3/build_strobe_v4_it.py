# -*- coding: utf-8 -*-
"""Build STROBE_checklist_en_v4_Italy.md for Manuscript_draft_v0.4.md (line numbers unchanged
from v0.3: 293 lines; only wording changed inside existing lines)."""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-意大利INAIL月度申报测量审计"
V3 = S3 / "STROBE_checklist_en_v3_Italy.md"
MS04 = S3 / "Manuscript_draft_v0.4.md"
OUT = S3 / "STROBE_checklist_en_v4_Italy.md"

ms = MS04.read_text(encoding="utf-8")
lines = ms.splitlines()
assert len(lines) == 293, len(lines)
sha = hashlib.sha256(MS04.read_bytes()).hexdigest()
t = V3.read_text(encoding="utf-8")
old_hdr = "Manuscript: Manuscript_draft_v0.3.md (293 lines, SHA-256 b5d7c15a7e0fa88eabacfbc3e4061bb56d7d15873235f933afa907749204151d)"
assert old_hdr in t
t = t.replace(old_hdr, f"Manuscript: Manuscript_draft_v0.4.md (293 lines, SHA-256 {sha})")
anchors = {
    1: "# Snapshot revisions", 3: "## Abstract", 5: "**Objectives**", 7: "**Methods**", 9: "**Results**",
    11: "**Conclusions**", 13: "**Key words:**", 15: "## Key Message", 19: "## Introduction",
    29: "## Materials and Methods", 31: "### Study design and reporting", 35: "### Data sources and frozen files",
    39: "### Definitions", 47: "### Audit procedures", 63: "### Software and verification", 67: "## Results",
    69: "### Closure and headline counts", 75: "### Two-snapshot revision and backfill",
    81: "### Reporting lag and right truncation", 87: "### Non-determinate classification",
    93: "### Approval funnel and external comparison", 101: "## Discussion", 119: "## Acknowledgements",
    123: "## Funding", 127: "## Conflicts of interest", 131: "## Author contributions",
    135: "## Data sharing statement", 139: "## References", 165: "## Tables", 167: "### Table 1.",
    185: "### Table 2.", 220: "### Table 3.", 249: "### Table 4.", 285: "### Figure legends",
}
for ln, frag in anchors.items():
    assert frag in lines[ln - 1], (ln, frag, lines[ln - 1][:50])
assert "- Reported: 33." in t and "- Not applicable: 1 (item 6b" in t and "- Partial: 0." in t
assert "33 of 33 (100%)" in t and "33 of 34 (97.1%)" in t
assert len([x for x in t.splitlines() if x.startswith("| ") and "| Reported |" in x]) == 33
OUT.write_text(t, encoding="utf-8", newline="\n")
print("wrote", OUT, "bytes", OUT.stat().st_size, "sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())
