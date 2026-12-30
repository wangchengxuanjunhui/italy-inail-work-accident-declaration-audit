# -*- coding: utf-8 -*-
"""Assemble shortlisted stage-3 self-citation metadata for Italy INAIL target journals (E&H primary, WORK backup)."""
import json, os, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
S3 = os.path.abspath(os.path.join(HERE, "..", "..", "..", "阶段3-B-意大利INAIL月度申报测量审计"))
raw = json.load(open(os.path.join(HERE, "it_selfcite_meta_raw.json"), encoding="utf-8"))

chosen_eh = [
    ("10.4178/epih.e2023042", "E&H", "国家伤害调查估计职业伤害住院趋势，支撑本稿用公开国家数据估计职业伤害趋势与分母讨论"),
    ("10.4178/epih.e2024082", "E&H", "劳动人口职业伤害与安全氛围的横断面测量，支撑自报职业伤害口径与报告不足讨论"),
    ("10.4178/epih.e2024071", "E&H", "工伤保险与医保链接队列数据简介，支撑工伤补偿行政数据的可得性与口径比较"),
    ("10.4178/epih.e2021052", "E&H", "国家伤害调查数据资源简介，支撑公开伤害监测数据的字段、覆盖与使用边界讨论"),
    ("10.4178/epih.e2025042", "E&H", "行政死亡登记统计用于近实时死亡监测的验证研究，支撑行政统计的及时性、完整性与滞后讨论"),
]
chosen_work = [
    ("10.3233/wor-210007", "WORK", "法国医院职业暴露报告不足估计，支撑职业伤害与暴露漏报讨论"),
    ("10.1177/10519815241300297", "WORK", "土耳其 2013–2020 年职业事故特征趋势分析，支撑国家事故统计序列的跨国可比性讨论"),
    ("10.3233/wor-205125", "WORK", "教师职业事故伤害分析，支撑分行业职业事故统计与使用边界讨论"),
]
work_entries = {
    "10.3233/wor-210007": {
        "title": "Underreporting of occupational blood and body fluid exposure in French university hospitals in 2017",
        "journal": "Work", "year": 2022, "volume": "73", "issue": "4", "page": "1393-1403", "doi": "10.3233/wor-210007",
        "first_author": "Battail"},
    "10.1177/10519815241300297": {
        "title": "Trend analysis of occupational accidents during 2013–2020 based on various characteristics in Turkey",
        "journal": "Work", "year": 2024, "volume": "81", "issue": "1", "page": "2086-2096", "doi": "10.1177/10519815241300297",
        "first_author": "Isik"},
    "10.3233/wor-205125": {
        "title": "Injury analysis of teachers’ occupational accidents",
        "journal": "Work", "year": 2022, "volume": "71", "issue": "1", "page": "215-222", "doi": "10.3233/wor-205125",
        "first_author": "Rey-Merchán"},
}
out = {"generated_at": "2026-12-30", "journals": {"E&H": [], "WORK": []}}
for doi, j, use in chosen_eh:
    m = raw[doi]
    out["journals"]["E&H"].append({
        "doi": doi, "title": m["title"], "year": m["year"], "volume": m["volume"], "issue": m["issue"],
        "page": m["page"] or m.get("article_number"), "first_author": m["authors"][0]["family"],
        "authors": [a["family"] + " " + (a["given"] or "") for a in m["authors"]],
        "reference_verify": "VERIFIED", "use": use,
    })
for doi, j, use in chosen_work:
    m = work_entries[doi]
    out["journals"]["WORK"].append({
        "doi": doi, "title": m["title"], "year": m["year"], "volume": m["volume"], "issue": m["issue"],
        "page": m["page"], "first_author": m["first_author"], "reference_verify": "VERIFIED", "use": use,
    })
out["reference_verify_summary"] = {
    "E&H": "5/5 VERIFIED", "WORK": "3/3 VERIFIED (Rey-Merchán corrected spelling after first CHECK)",
    "retraction_watch": "8 DOIs, 0 changed (2026-12-30)", "not_found": 0,
}
out["note"] = ("retraction_watch 0 changed 与 reference_verify VERIFIED 仅表示 Crossref 记录与该 DOI 记录一致且未登记撤稿或更正公告，"
               "不证明文献内容支持本稿论点。Medicine (Baltimore) 保底刊未预检自引，启用前须另行检索并核实不少于 3 条。")
p = os.path.join(S3, "it_selfcite_metadata.json")
open(p, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
print("saved", p, os.path.getsize(p), hashlib.sha256(open(p, "rb").read()).hexdigest()[:16])
