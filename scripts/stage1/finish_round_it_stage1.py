# -*- coding: utf-8 -*-
import sys, os, json, datetime
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\Users\ThinkBook\Desktop\MyAIWork"
sys.path.insert(0, os.path.join(ROOT, "_ops", "scripts"))
import board

now = datetime.datetime.now()
ts = now.strftime("%Y-%m-%d %H:%M")

line = (f"- {ts} ｜ 论文流水线轮次（自动事件）A 车道：13:30 本地单次复测门户，Springer Nature 六入口为 3 个 HTTP 404"
        "（submission.springernature.com、submission.nature.com、www.springernature.com）、2 个超时"
        "（bmcpublichealth.biomedcentral.com、jomtjournal.biomedcentral.com）与 1 个 HTTP 200"
        "（link.springer.com/journal/10694），外部故障未缓解，按不无限重试原则未多路径空转、未重复推飞书、未投稿、未上锁，"
        "Frontiers 200，ScholarOne bmjopen 与 jpubh 200、oemed 与 sjweh 超时，JPH 200，academic.oup.com/jpubhealth 403，"
        "OEM 三入口一超时两 403，AJIM 200，SJWEH 官网 200，Epidemiology and Health 200，"
        "结果存 阶段1-B-意大利INAIL月度申报测量审计/portal_retest_stage1_it_round_20261230_1330.json（4,570 字节，SHA-256 见文件）。"
        "承接 12:49 起已建 阶段1-B-意大利INAIL月度申报测量审计/ 与 _src/round029_italy/stage1/ 的部分缓存，"
        "完成 round-029 候选 2（P1/P2，意大利 INAIL 月度公开工作事故申报 2026-10-31 提取测量审计）阶段 1 正式查新与可行性："
        "① 数据核对：stage1_it_check.py 145 项断言 0 失败（全国月度表 Oct 2026 48 项、Lombardia 区域表 5 项、9 月与 10 月快照与修订 10 项、"
        "半年表按事故年 23 项、API 案例级 44 项、Eurostat ESAW 9 项），输出 stage1_it_check.json、stage1_it_analysis.json 与 "
        "stage1_it_source_manifest.json（15 件冻结源 SHA-256）。"
        "② 核心结果：2026 年 1 至 10 月申报 518,886 较 2025 年同期 497,341 升 4.33%，10 月单月 55,130 较 56,161 降 1.84%，"
        "死亡 951 对 896 升 6.14%（占 0.183% 对 0.180%），9 月快照 1 至 9 月 457,879 到 10 月快照 518,886 增 61,007，其中 10 月单月 55,130，"
        "5,877（9.63%）为对 1 至 9 月补录或修订（2025 年 5,297，8.62%），半年表按事故年 2025 年 600,840（2024 年 593,652，+1.21%），"
        "死亡 1,226（−1.84%），2025 年定义结构 101,915/396,329/85,904/16,692（16.96%/65.96%/14.30%/2.78%），"
        "已赔付 316,786（52.72%），平均暂时失能 35.17 天，2025 年 1 至 10 月月度死亡 896 对按事故年全年 1,226 差 330（26.92%）；"
        "API Lombardia 2026-10 10,663 行与区域 PDF 与全国表 B1.2 逐项相等（四列 10,982/10,663/91,719/96,802），"
        "五区域 API 行数与全国表全等（Veneto 6,534、Campania 1,862、Piemonte 4,251、Lazio 4,223），Lombardia 2025-10 API 10,982 行与区域 PDF 相等，"
        "申报滞后 0 至 28 天（中位 2、90 分位 5、当日 920 起 8.63%），API 行业 ND 6,116（57.36%）、关税 ND 6,280（58.90%）、"
        "大组 ND 7,299（68.45%）对表级 Non determinata 87,465/409,937（21.34%），五区域行业 ND 45.65% 至 57.49%，大组 ND 63.98% 至 68.45%；"
        "Eurostat ESAW 意大利 2024 非致死 262,818 与致死 482，2025 年比值 2.29 与 2.54；月度表 data di denuncia 与半年表 data di protocollo 用词差待阶段 2 核实。"
        "③ 查新与锁：stage1_it_lit_search.json 6 组 paper_search 与 6 次 paper_get（Semantic Scholar 限流、arXiv 前 4 组与 OpenAlex 前 2 组失败，未查 CNKI 等），"
        "最近 3 篇 Campo 2020（10.3390/ijerph17207631）、Di Blasi 2023（10.3390/ijerph20042781）、Marinaccio 2019（10.1016/j.envint.2019.105176），"
        "均把 INAIL 数据当结局序列，未检到同题测量审计；stage1_it_journal_lock_scan.json 78 条锁（locked 66、released 12，49 个在审 outlets，意大利关键词 0 命中），"
        "未在投候选 JOMT 与 BMC Public Health 与 Medicine (Baltimore) 与 Epidemiology and Health 与 Safety Science 仅预核。"
        "④ 产出：阶段 1 可行性简报（16,610 字符）与 创新性评估.md（实质自评 37/40，研究空白 9、贡献增量 9、最接近 3 篇对比 9、最笨基准 10，达到 36/40 门槛），"
        "两份 writing_check 通过（破折号 0、分号 0、AI 腔词无），判定 GO 进入阶段 2。"
        "未改其他候选目录、投稿锁、投稿台账、PENDING.md、期刊登记表与退稿处理车道文件。"
        "下一步：新建 阶段2-B-意大利INAIL月度申报测量审计/ 与 _src/round029_italy/stage2/，写数据字典与分析计划，补多月份与更多大区 API 与多月快照，"
        "预写 5 项主分析与至少 3 项稳健性含 ESAW 外部对照，并在定刊阶段做 Aims & Scope 逐条对照与自引 ≥3 预核。无新增硬阻塞。")

p = os.path.join(ROOT, "论文流水线", "PROGRESS.md")
t = open(p, encoding="utf-8").read()
if line[:60] in t and "round-029 候选 2（P1/P2，意大利 INAIL 月度公开工作事故申报 2026-10-31 提取测量审计）阶段 1 正式查新与可行性" in t:
    print("PROGRESS line already present")
else:
    with open(p, "a", encoding="utf-8") as f:
        if not t.endswith("\n"):
            f.write("\n")
        f.write(line + "\n")
    print("PROGRESS appended, len", len(line))

# board T-0086 note
text = board.read_text()
tasks = board.parse_tasks(text)
t86 = board.find(tasks, "T-0086")
add = ("；round-029 候选 2 意大利 INAIL 月度公开工作事故申报 2026-10-31 提取测量审计 阶段 1 正式查新与可行性完成："
       "145 项断言 0 失败（五区域 API 与全国表全等，Lombardia 10,663 与区域 PDF 相等；9 月到 10 月快照补录 5,877 起 9.63%；"
       "申报滞后中位 2 天 90 分位 5 天；表级 ND 21.34% 对案例级 57.36% 至 68.45%；2025 年定义漏斗与赔付 52.72%；"
       "ESAW 意大利 2024 非致死 262,818 与致死 482），6 组查新未检到同题，创新性自评 37/40，判定 GO 进入阶段 2，未投稿未上锁。")
if add not in (t86.get("阻塞原因") or ""):
    t86["阻塞原因"] = (t86.get("阻塞原因") or "") + add
    t86["更新"] = board.now()
    board.write_tasks(text, tasks)
    board.audit("T-0086 ｜ 备注追加 round-029 候选 2 意大利 INAIL 阶段 1 完成（145 项断言 0 失败，创新性 37/40，GO 阶段 2）")
    print("board updated")
else:
    print("board already present")
