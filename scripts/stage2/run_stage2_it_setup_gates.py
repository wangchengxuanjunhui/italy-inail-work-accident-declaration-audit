# -*- coding: utf-8 -*-
"""Run writing_check, gate_text and writing-gate on the two stage-2 setup docs."""
import os, json, hashlib, subprocess, sys, re

BASE = os.path.dirname(os.path.abspath(__file__))
STAGE2 = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段2-B-意大利INAIL月度申报测量审计"))
ROOT = r"C:\Users\ThinkBook\Desktop\MyAIWork"
WC = os.path.join(ROOT, "_ops", "scripts", "writing_check.py")
GT = r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py"
WG = r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py"
DOCS = ["数据字典.md", "分析计划.md"]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


res = {"generated": __import__("time").strftime("%Y-%m-%dT%H:%M:%S"), "docs": {}}
all_pass = True
for d in DOCS:
    p = os.path.join(STAGE2, d)
    rc1, out1 = run([sys.executable, WC, p])
    rc2, out2 = run([sys.executable, GT, p])
    rc3, out3 = run([sys.executable, WG, p])
    wc_pass = rc1 == 0 and "通过" in out1
    gt_fail = re.search(r"FAIL\s+(\d+)", out2)
    gt_warn = re.search(r"WARN\s+(\d+)", out2)
    gt_fail_n = int(gt_fail.group(1)) if gt_fail else None
    gt_warn_n = int(gt_warn.group(1)) if gt_warn else None
    gt_pass = rc2 == 0 and gt_fail_n == 0 and gt_warn_n == 0
    wg_verdict = "UNKNOWN"
    for line in out3.splitlines():
        if "判定:" in line:
            if "PASS_WITH_WARN" in line:
                wg_verdict = "PASS_WITH_WARN"
            elif "PASS" in line:
                wg_verdict = "PASS"
            elif "FAIL" in line:
                wg_verdict = "FAIL"
    m_ai = re.search(r"AI 率[:：]\s*([\d.]+)", out3)
    ai_rate = float(m_ai.group(1)) if m_ai else None
    wg_pass = wg_verdict in ("PASS", "PASS_WITH_WARN") and (ai_rate is not None and ai_rate <= 75)
    all_pass = all_pass and wc_pass and gt_pass and wg_pass
    res["docs"][d] = {
        "bytes": os.path.getsize(p), "sha256": sha256(p),
        "writing_check_pass": wc_pass, "writing_check_tail": out1.strip().splitlines()[-6:],
        "gate_text_pass": gt_pass, "gate_text_fail": gt_fail_n, "gate_text_warn": gt_warn_n,
        "gate_text_tail": out2.strip().splitlines()[-2:],
        "writing_gate_verdict": wg_verdict, "writing_gate_ai_rate": ai_rate,
        "writing_gate_pass": wg_pass,
    }
    print(d, "wc", wc_pass, "gt", gt_pass, gt_fail_n, gt_warn_n, "wg", wg_verdict, ai_rate)

res["all_pass"] = all_pass
outp = os.path.join(STAGE2, "stage2_it_setup_gates.json")
json.dump(res, open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("all_pass", all_pass, "bytes", os.path.getsize(outp), "sha256", sha256(outp))
