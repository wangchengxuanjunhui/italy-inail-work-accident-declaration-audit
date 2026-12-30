# -*- coding: utf-8 -*-
"""Build STROBE_checklist_en_v2_Italy.md for Manuscript_draft_v0.2.md.

Anchors for lines 1-283 are unchanged from v1 (the v0.2 edits were in-place
substitutions on the same lines); the Figure legends section is appended on
lines 285-293.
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
V1 = S3 / "STROBE_checklist_en_v1_Italy.md"
MS02 = S3 / "Manuscript_draft_v0.2.md"
OUT = S3 / "STROBE_checklist_en_v2_Italy.md"

ms = MS02.read_text(encoding="utf-8")
lines = ms.splitlines()
nlines = len(lines)
assert nlines == 293, nlines
sha = hashlib.sha256(MS02.read_bytes()).hexdigest()

t = V1.read_text(encoding="utf-8")
old_hdr = "Manuscript: Manuscript_draft_v0.1.md (283 lines, SHA-256 fb6b1634093c1f1a5f5e67764d97a7d3bc38427ceb69b016f6c3c3e4466b1ce0)"
assert old_hdr in t
t = t.replace(old_hdr, f"Manuscript: Manuscript_draft_v0.2.md ({nlines} lines, SHA-256 {sha})")

repl = [
    ("| 14a | Descriptive characteristics | Reported | 69-99; Tables 1-4 |",
     "| 14a | Descriptive characteristics | Reported | 69-99; Tables 1-4; Figures 1-2 |"),
    ("| 14b | Number of outcome events or summary measures | Reported | 69-99; Tables 1-4 |",
     "| 14b | Number of outcome events or summary measures | Reported | 69-99; Tables 1-4; Figures 1-2 |"),
    ("| 15 | Numbers of outcome events or summary measures | Reported | 69-99; Tables 1-4 |",
     "| 15 | Numbers of outcome events or summary measures | Reported | 69-99; Tables 1-4; Figure legends (lines 285-293) |"),
]
for old, new in repl:
    assert t.count(old) == 1, (old[:60], t.count(old))
    t = t.replace(old, new)

checks = {
    1: "# Snapshot revisions",
    3: "## Abstract",
    5: "**Objectives**",
    7: "**Methods**",
    9: "**Results**",
    11: "**Conclusions**",
    13: "**Key words:**",
    15: "## Key Message",
    19: "## Introduction",
    29: "## Materials and Methods",
    31: "### Study design and reporting",
    35: "### Data sources and frozen files",
    39: "### Definitions",
    47: "### Audit procedures",
    63: "### Software and verification",
    67: "## Results",
    69: "### Closure and headline counts",
    75: "### Two-snapshot revision and backfill",
    81: "### Reporting lag and right truncation",
    87: "### Non-determinate classification",
    93: "### Approval funnel and external comparison",
    101: "## Discussion",
    119: "## Acknowledgements",
    123: "## Funding",
    127: "## Conflicts of interest",
    131: "## Author contributions",
    135: "## Data sharing statement",
    139: "## References",
    165: "## Tables",
    167: "### Table 1.",
    185: "### Table 2.",
    220: "### Table 3.",
    249: "### Table 4.",
    285: "### Figure legends",
    287: "**Figure 1.",
    289: "![Figure 1]",
    291: "**Figure 2.",
    293: "![Figure 2]",
}
for ln, prefix in checks.items():
    assert lines[ln - 1].startswith(prefix), (ln, lines[ln - 1][:70], prefix)

items = [l for l in t.splitlines() if re.match(r"^\| \d+[a-z]? ", l)]
reported = [l for l in items if "| Reported |" in l]
na = [l for l in items if "| Not applicable |" in l]
partial = [l for l in items if "| Partial |" in l]
assert len(items) == 34 and len(reported) == 33 and len(na) == 1 and len(partial) == 0

OUT.write_text(t, encoding="utf-8", newline="\n")
print("wrote", OUT, "bytes", OUT.stat().st_size, "sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())
print("lines", len(t.splitlines()), "items", len(items), "reported", len(reported), "na", len(na))
assert "Manuscript_draft_v0.1.md" not in t and "283 lines" not in t
