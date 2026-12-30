# -*- coding: utf-8 -*-
"""Journal-lock scan for Italy INAIL stage-1 candidate (2026-12-30)."""
import os, json, datetime, collections

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(BASE, "..", "..", "..", ".."))
LOCK = os.path.join(ROOT, "_ops", "submission-locks.json")
OUT = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段1-B-意大利INAIL月度申报测量审计", "stage1_it_journal_lock_scan.json"))

d = json.load(open(LOCK, encoding="utf-8"))
locks = d["locks"]
locked_outlets = collections.Counter()
locked_rows = []
released_outlets = collections.Counter()
for k, v in locks.items():
    if v.get("state") == "locked":
        for o, t in v.get("targets", {}).items():
            locked_outlets[o] += 1
            locked_rows.append({"outlet": o, "ref": t.get("ref"), "submitted": t.get("submitted"), "title": (v.get("title") or "")[:120]})
    else:
        for o, t in v.get("targets", {}).items():
            released_outlets[o] += 1

kw = ["inail", "italy", "italia", "infortuni", "italian"]
hits = []
for k, v in locks.items():
    blob = (k + " " + json.dumps(v, ensure_ascii=False)).lower()
    if any(w in blob for w in kw):
        hits.append({"title": v.get("title"), "state": v.get("state")})

# candidate journals: SCI(E) occupational/public-health/general journals NOT currently locked,
# taken from 期刊登记表.md (registry rows) with source dates recorded there.
candidates = [
    {"journal": "Journal of Occupational Medicine and Toxicology", "publisher": "BMC / Springer Nature", "indexed": "SCIE", "jcr": "Q2 (Public, Environmental & Occupational Health, 2026)", "cas_new": "2026 新锐: 医学 3 区 / 公卫 3 区", "if": "3.2 (2026)", "apc": "APC GBP 2,290 / USD 3,090 / EUR 2,590 (registry 2026-12-27)", "cycle": "初审中位 10-16 天; 首决定 25-50 天; 整体 3-7 个月", "acceptance": "40-55%", "registry_date": "2026-12-27", "locked": locked_outlets.get("Journal of Occupational Medicine and Toxicology", 0), "note": "Springer Nature portal currently returns 404/timeout on bmc sites; portal health is a submission risk"},
    {"journal": "BMC Public Health", "publisher": "BMC / Springer Nature", "indexed": "SCIE", "jcr": "待核", "cas_new": "2026 新锐: 医学 2 区", "if": "4.4 (2026)", "apc": "EUR 3,150 / USD 3,450 / GBP 2,690", "cycle": "录用约 50%; LetPub 用户约 1.0 个月", "acceptance": "约 50%", "registry_date": "2026-12-24", "locked": locked_outlets.get("BMC Public Health", 0), "note": "scope 含 Injury and violence prevention 与 Occupational health (registry note 2026-12-28); APC high, author previously called it expensive; portal risk same as above"},
    {"journal": "Medicine (Baltimore)", "publisher": "Wolters Kluwer", "indexed": "SCIE", "jcr": "Q2 (2024; 医学综合 113/336)", "cas_new": "2026 新锐: 医学 4 区", "if": "2.0 (2025 JIF, 二手)", "apc": "Original Studies USD 2,250 (Ovid 2026-12-27 直读)", "cycle": "首次决定约 28 天; 投稿→录用中位 110 天", "acceptance": "约 53.2%", "registry_date": "2026-12-24 / 2026-12-27", "locked": locked_outlets.get("Medicine (Baltimore)", 0), "note": "官方要求公开数据集分析须有独立证据支持主发现 (registry 2026-12-27); 保底定位"},
    {"journal": "Epidemiology and Health", "publisher": "Korean Society of Epidemiology", "indexed": "SCIE", "jcr": "Q2 (2025 JIF 2.4)", "cas_new": "新锐 2026 医学 3 区 (二手)", "if": "2.4 (2025)", "apc": "USD 800 (full) / USD 500 (brief)", "cycle": "首次决定 19 天; 接受至出版 20 天", "acceptance": "9% (近 12 个月)", "registry_date": "2026-12-29", "locked": locked_outlets.get("Epidemiology and Health", 0), "note": "low acceptance 9%"},
    {"journal": "Safety Science", "publisher": "Elsevier", "indexed": "SCIE", "jcr": "JCR 分区待核", "cas_new": "2026 新锐: 工程技术 2 区", "if": "6.2 (2025)", "apc": "0 (subscription)", "cycle": "约 3.1 个月", "acceptance": "约 50%", "registry_date": "2026-12-24", "locked": locked_outlets.get("Safety Science", 0), "note": "released from a 2026-12-29 rejection of a related safety-measurement manuscript (lack of sufficient novelty / too premature); scope fit must be re-justified, not automatic"},
]
out = {
    "generated": datetime.datetime.now().isoformat(timespec="seconds"),
    "source": LOCK,
    "locks_updated": d.get("updated"),
    "total_lock_records": len(locks),
    "locked_records": sum(1 for v in locks.values() if v.get("state") == "locked"),
    "released_records": sum(1 for v in locks.values() if v.get("state") != "locked"),
    "locked_journal_outlets": dict(locked_outlets),
    "released_outlets": dict(released_outlets),
    "italy_related_lock_hits": hits,
    "candidate_journals_not_locked": candidates,
    "decision": "No journal locked for Italy; candidate direction recorded for stage 1. Final journal selection deferred to stage 3 (三问比较 + Aims & Scope 逐条对照 + 本刊自引 >= 3). Note: most occupational-health journals currently hold an unresolved in-review submission (AJIM, SJWEH, JPH, OEM, BMJ Open, PHR, Public Health, Frontiers Public Health, IAOE, AWEH, IJOMEH, SHAW, JOH, Occupational Medicine, PLOS ONE) and are excluded until decisions.",
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("saved", OUT, "locked_outlets", len(locked_outlets))
