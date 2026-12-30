# -*- coding: utf-8 -*-
"""Finalize stage-2 Italy: run three document gates on all stage-2 markdown docs
and write stage2_it_gates_log.json + stage2_it_output_manifest.json."""
import os, re, json, hashlib, subprocess, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段2-B-意大利INAIL月度申报测量审计"))
WC = r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts\writing_check.py"
GT = r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py"
WG = r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py"

DOCS = ["数据字典.md", "分析计划.md", "结果.md", "稳健性与外部对照.md", "数字对账.md", "创新性评估_阶段2.md", "阶段2判定.md"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


log = {"generated_at": datetime.datetime.now().isoformat(timespec="seconds"), "docs": {}, "all_pass": True}
for d in DOCS:
    path = os.path.join(OUT, d)
    rc1, o1 = run(["python", WC, path])
    rc2, o2 = run(["python", GT, path])
    rc3, o3 = run(["python", WG, path])
    m = re.search(r"AI 率:\s*([\d.]+)", o3)
    ai = float(m.group(1)) if m else None
    pass_wg = "判定: **PASS**" in o3 or "判定: PASS" in o3
    gt_ok = "FAIL 0" in o2
    wc_ok = rc1 == 0
    entry = {
        "writing_check_exit": rc1, "writing_check_pass": wc_ok,
        "gate_text_fail0": gt_ok, "gate_text_tail": [x for x in o2.splitlines() if "FAIL" in x or "结论" in x][-3:],
        "writing_gate_exit": rc3, "writing_gate_pass": pass_wg, "ai_rate": ai,
        "ai_level": "low" if (ai is not None and ai < 60) else "check",
    }
    entry["all_pass"] = bool(wc_ok and gt_ok and pass_wg and (ai is None or ai < 60))
    entry["ai_note"] = "writing-gate PASS threshold is low (<60). Stage-2 working docs run 37.1-46.2 low. Stage-3 manuscript must reach <=40 per 质量标准 第十三节."
    log["docs"][d] = entry
    log["all_pass"] = log["all_pass"] and entry["all_pass"]
    print(d, entry["all_pass"], "AI", ai, "wc", rc1, "gt_fail0", gt_ok, "wg", pass_wg)

# paper_quality_gate: stage-2 folder is not the submission directory; record its expected state
pg_path = os.path.join(OUT, "Quality_gate_report.md")
pg_txt = open(pg_path, encoding="utf-8").read() if os.path.exists(pg_path) else ""
log["paper_quality_gate_stage2_expected_fail"] = {
    "note": "stage 2 folder is not a submission directory. paper_quality_gate.py was run on 2026-12-30 14:02 and returned FAIL as expected because it requires 创新性评估.md (stage-2 file is 创新性评估_阶段2.md), >=2 figures and gate B report, which are stage-3 deliverables.",
    "report_present": bool(pg_txt), "contains_FAIL": "FAIL" in pg_txt,
}
log["paper_quality_gate_stage2_note"] = "stage 3 must create 创新性评估.md, figures, gate B and rerun paper_quality_gate.py to PASS before submission"
with open(os.path.join(OUT, "stage2_it_gates_log.json"), "w", encoding="utf-8") as f:
    json.dump(log, f, ensure_ascii=False, indent=1)

# output manifest
files = []
for fn in DOCS + ["Quality_gate_report.md"]:
    p = os.path.join(OUT, fn)
    if os.path.exists(p):
        files.append({"file": fn, "bytes": os.path.getsize(p), "sha256": sha256(p), "kind": "doc"})
for fn in ["it_monthly_panel_2025_2026.csv", "it_region_panel_2025_2026.csv", "it_snapshot_revision_panel.csv",
           "it_snapshot_month_decomposition_panel.csv", "it_nd_structure_panel.csv",
           "it_semestral_funnel_panel.csv", "it_esaw_panel_2008_2024.csv"]:
    p = os.path.join(OUT, fn)
    files.append({"file": fn, "bytes": os.path.getsize(p), "sha256": sha256(p), "kind": "panel_csv"})
for fn in ["stage2_it_results.json", "stage2_it_check.json", "stage2_it_verify.json",
           "stage2_it_numbers_reconciliation.json", "stage2_it_gates_log.json",
           "stage2_it_source_manifest.json", "stage2_it_zip_checks.json", "stage2_it_setup_gates.json"]:
    p = os.path.join(OUT, fn)
    if os.path.exists(p):
        files.append({"file": fn, "bytes": os.path.getsize(p), "sha256": sha256(p), "kind": "json"})
for fn in ["build_it_stage2_panel.py", "verify_it_stage2.py", "reconcile_stage2_it_docs.py", "finish_stage2_it.py",
           "build_stage2_it_quickcheck.py", "build_stage2_it_source_manifest.py"]:
    p = os.path.join(BASE, fn)
    if os.path.exists(p):
        files.append({"file": fn, "bytes": os.path.getsize(p), "sha256": sha256(p), "kind": "script", "dir": "_src/round029_italy/stage2"})
manifest = {"generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
            "count": len(files), "files": files}
with open(os.path.join(OUT, "stage2_it_output_manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=1)
print("gates all_pass", log["all_pass"], "output manifest files", len(files))
