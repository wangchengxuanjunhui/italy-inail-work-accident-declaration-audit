# -*- coding: utf-8 -*-
"""Run Gate C (gate_text) on the E&H v0.5 proof DOCX files and the
writing-gate on the manuscript, cover letter and title page proofs; write logs
and a summary JSON (round-029 candidate 2, Italy)."""
import collections
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-意大利INAIL月度申报测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round029_italy" / "stage3"
GATE_TEXT = Path(r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py")
WRITING_GATE = Path(r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py")

PROOF = [
    ("manuscript", "Manuscript_EH_v0.5_门A校样.docx"),
    ("table1", "Table_1_EH_v0.5_门A校样.docx"),
    ("table2", "Table_2_EH_v0.5_门A校样.docx"),
    ("table3", "Table_3_EH_v0.5_门A校样.docx"),
    ("table4", "Table_4_EH_v0.5_门A校样.docx"),
    ("table5", "Table_5_EH_v0.5_门A校样.docx"),
    ("strobe", "STROBE_v5_EH_门A校样.docx"),
    ("supp", "Supplementary_Tables_S1_S9_EH_v0.5_门A校样.docx"),
    ("title_page", "Title_Page_EH_v0.6.docx"),
    ("cover_letter", "Cover_Letter_EH_v0.5.docx"),
]


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    out = {
        "task": "round-029 Italy candidate 2 stage 3 v0.5 E&H proof set: Gate C + proof writing-gate",
        "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "gateC": [],
        "writing_gate": [],
        "all_pass": True,
    }
    for i, (key, name) in enumerate(PROOF, 1):
        p = STAGE3 / name
        cp = subprocess.run([sys.executable, str(GATE_TEXT), str(p)],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
        txt = cp.stdout + cp.stderr
        log = SRC / f"gateC_eh_v05_proof_{i}_{key}_20261231.log"
        log.write_text(txt, encoding="utf-8-sig")
        m = re.search(r"FAIL\s*(\d+)\s*/\s*WARN\s*(\d+)", txt)
        fail, warn = (int(m.group(1)), int(m.group(2))) if m else (None, None)
        ok = cp.returncode == 0 and fail == 0
        out["gateC"].append({
            "key": key, "docx": name, "bytes": p.stat().st_size, "sha256": sha256(p),
            "returncode": cp.returncode, "fail": fail, "warn": warn, "ok": ok,
            "log": log.name, "log_sha256": sha256(log),
            "tail": "\n".join(txt.strip().splitlines()[-3:]),
        })
        out["all_pass"] = out["all_pass"] and ok
        print("gateC", key, fail, warn, ok, flush=True)

    for key, name in (("manuscript", PROOF[0][1]), ("cover_letter", PROOF[9][1]),
                      ("title_page", PROOF[8][1])):
        ms = STAGE3 / name
        cp = subprocess.run([sys.executable, str(WRITING_GATE), "--json", str(ms)],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
        log = SRC / f"eh_v05_writing_gate_proof_{key}_20261231.log"
        log.write_text(cp.stdout + cp.stderr, encoding="utf-8")
        try:
            arr = json.loads(cp.stdout)
            info = arr[0] if isinstance(arr, list) and arr else (arr if isinstance(arr, dict) else {})
        except Exception as e:  # noqa: BLE001
            info = {"parse_error": repr(e)[:200]}
        ai = info.get("ai", {}) if isinstance(info.get("ai"), dict) else {}
        findings = info.get("findings", [])
        counts = collections.Counter(f.get("rule") for f in findings)
        ai_score = ai.get("ai_score")
        rec = {
            "key": key, "docx": name, "returncode": cp.returncode,
            "verdict": info.get("level"), "reason": info.get("reason"),
            "ai_score": ai_score, "ai_risk": ai.get("risk"),
            "ai_under_40": (ai_score is not None and ai_score < 40),
            "finding_counts": dict(counts),
            "passed": cp.returncode == 0 and info.get("level") in ("PASS", "PASS_WITH_WARN"),
            "log": log.name, "log_sha256": sha256(log),
        }
        out["writing_gate"].append(rec)
        out["all_pass"] = out["all_pass"] and rec["passed"]
        print("writing_gate", key, rec["verdict"], ai_score, dict(counts), flush=True)
    outp = SRC / "stage3_v05_eh_proof_gates_it.json"
    body = json.dumps(out, ensure_ascii=False, indent=2) + "\n"
    outp.write_text(body, encoding="utf-8")
    (STAGE3 / outp.name).write_text(body, encoding="utf-8")
    print("all_pass", out["all_pass"])


if __name__ == "__main__":
    main()
