# -*- coding: utf-8 -*-
"""Run writing_check, gate_text and writing-gate on Italy stage 3 v0.4 documents."""
import datetime
import json
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-意大利INAIL月度申报测量审计"
PY = sys.executable
WRITING_CHECK = r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts\writing_check.py"
GATE_TEXT = r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py"
WRITING_GATE = r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py"

docs = [
    ("manuscript_v04", S3 / "Manuscript_draft_v0.4.md"),
    ("title_page_v04", S3 / "Title_Page_EH_v0.4.md"),
    ("strobe_v04", S3 / "STROBE_checklist_en_v4_Italy.md"),
    ("supp_tables_s1_s7", S3 / "Supplementary_Tables_S1_S7_Italy.md"),
    ("numbers_traceability_v04", S3 / "Numbers_traceability_stage3_v04_Italy.md"),
    ("figure_captions", S3 / "figures" / "figure_captions.md"),
    ("gateB_adjudication_v1", S3 / "对抗自审_EH_v1.md"),
    ("gateB_adjudication_v2", S3 / "对抗自审_EH_v2.md"),
    ("v03_record", S3 / "阶段3_v0.3_门B对抗与v0.3修订与数字对账记录_20261230.md"),
    ("v04_record", S3 / "阶段3_v0.4_门B复评与v0.4修订与数字对账记录_20261230.md"),
]


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {"cmd": cmd, "returncode": p.returncode, "stdout": p.stdout, "stderr": p.stderr}


out = {"generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "documents": {}}
all_pass = True
for tag, path in docs:
    if not path.exists():
        print(tag, "MISSING", path)
        all_pass = False
        continue
    wc = run([PY, "-X", "utf8", WRITING_CHECK, str(path)])
    gt = run([PY, "-X", "utf8", GATE_TEXT, str(path), "--json"])
    wg = run([PY, "-X", "utf8", WRITING_GATE, str(path), "--json"])
    gt_json = None
    try:
        gt_json = json.loads(gt["stdout"])
    except Exception:
        pass
    wg_json = None
    try:
        wg_json = json.loads(wg["stdout"])
    except Exception:
        pass
    out["documents"][tag] = {"path": str(path), "bytes": path.stat().st_size, "writing_check": wc,
                             "gate_text": gt_json, "gate_text_rc": gt["returncode"],
                             "writing_gate": wg_json, "writing_gate_rc": wg["returncode"]}
    ok = wc["returncode"] == 0 and gt["returncode"] == 0 and wg["returncode"] == 0
    if not ok:
        all_pass = False
    wg_level = None
    ai = None
    if wg_json and isinstance(wg_json, list) and wg_json:
        wg_level = wg_json[0].get("level")
        ai = (wg_json[0].get("ai") or {}).get("ai_score")
    print(tag, "writing_check", wc["returncode"], "gate_text", gt["returncode"], "writing_gate", wg["returncode"],
          wg_level, "ai", ai)
    if wc["returncode"] != 0:
        print("  wc:", (wc["stdout"] + wc["stderr"]).strip()[:400].replace("\n", " | "))
    if gt["returncode"] != 0:
        print("  gt:", (gt["stdout"] + gt["stderr"]).strip()[:300].replace("\n", " "))
    if wg["returncode"] != 0:
        print("  wg:", (wg["stdout"] + wg["stderr"])[:300])

out["all_pass"] = all_pass
txt = json.dumps(out, ensure_ascii=False, indent=2) + "\n"
(HERE / "stage3_v04_doc_gates_it.json").write_text(txt, encoding="utf-8")
(S3 / "stage3_v04_doc_gates_it.json").write_text(txt, encoding="utf-8")
print("all_pass", all_pass)
