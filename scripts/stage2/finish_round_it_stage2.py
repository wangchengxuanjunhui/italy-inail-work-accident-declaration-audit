# -*- coding: utf-8 -*-
import sys, os, json, datetime
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\Users\ThinkBook\Desktop\MyAIWork"
sys.path.insert(0, os.path.join(ROOT, "_ops", "scripts"))
import board

now = datetime.datetime.now()
ts = now.strftime("%Y-%m-%d %H:%M")

line = (f"- {ts} ｜ 论文流水线轮次（自动事件）A 车道：14:02 本地单次复测门户，Springer Nature 六入口为 2 个 HTTP 200"
        "（link.springer.com/journal/10694 5.84 秒、bmcpublichealth.biomedcentral.com 4.71 秒）与 4 个 HTTP 404"
        "（submission.springernature.com、submission.nature.com、www.springernature.com、jomtjournal.biomedcentral.com，0.83 至 1.21 秒），"
        "外部故障未缓解，按不无限重试原则未多路径空转、未重复推飞书、未投稿、未上锁，Frontiers 200（0.82 秒），"
        "ScholarOne bmjopen 超时（16.37 秒）、oemed 200（1.79 秒）、jpubh 200（0.83 秒）、sjweh 200（11.30 秒），"
        "JPH 200（1.42 秒），academic.oup.com/jpubhealth 403（0.80 秒），OEM 三页均 403（0.81、0.78、0.74 秒），"
        "AJIM 200（1.54 秒），SJWEH 官网 200（1.84 秒），Epidemiology and Health 200（0.54 秒），"
        "结果存 阶段2-B-意大利INAIL月度申报测量审计/portal_retest_stage2_it_round_20261230_20261230_1402.json（4,461 字节，SHA-256 55fcca56d93e5446）。"
        "完成 round-029 候选 2（P1/P2，意大利 INAIL 月度公开工作事故申报 2026-10-31 提取测量审计）阶段 2 数据准备、面板构建、独立复核、稳健性与外部对照与文档门禁："
        "① 构建：新建 _src/round029_italy/stage2/build_it_stage2_panel.py（离线读取 36 件冻结源，先复核 36/36 SHA-256）生成 7 个派生 CSV 面板："
        "it_monthly_panel_2025_2026.csv 20 行（2,416 字节）、it_region_panel_2025_2026.csv 40 行（5,164）、it_snapshot_revision_panel.csv 10 行（510）、"
        "it_snapshot_month_decomposition_panel.csv 20 行（1,109）、it_nd_structure_panel.csv（7,308）、it_semestral_funnel_panel.csv（3,438）、"
        "it_esaw_panel_2008_2024.csv 17 行（1,461），以及 stage2_it_results.json（77,657 字节，SHA-256 651b5bda2d1f2429…）与 stage2_it_check.json"
        "（82,201 字节，SHA-256 3646e15ee58b698d…），841 项断言全部通过 0 失败。"
        "② 核心结果：全国月度表 B1 至 B2.5 18 张表 22 个 7 行模态块逐列闭合，2026 年 1 至 10 月 518,886 对 497,341（+4.33%），10 月单月 55,130 对 56,161（−1.84%），死亡 951 对 896（+6.14%），"
        "B1.1 三管理分支 409,937 加 21,380 加 87,569 等于 518,886，B1.1.1 Non determinata 87,465（21.34%）对 79,519（20.27%）；"
        "20 个区域 ZIP 1,016,227 行与全国 B1.2 四列 80/80 单元格全部相等，Lombardia 区域 PDF 四列 10,982、10,663、91,719、96,802 相等，"
        "五区域 2026-10 API 与 Lombardia 2025-10 API 的行数、方式、性别、死亡与区域 ZIP 10 月记录逐项相等；"
        "两期快照累计增量 61,007 等于 10 月单月 55,130 加补录 5,877（9.63%），2025 年 61,458 等于 56,161 加 5,297（8.62%），"
        "ZIP 按 DataProtocollo 补录 6,064 与 5,464，差额 187 与 167 精确拆为九月层 97 与 91（9 月单月快照 48,874 对 ZIP 48,777，47,332 对 47,241）加一至八月层 90 与 76"
        "（ZIP 1 至 8 月补录 292 与 244 对快照反推增量 202 与 168），按事故月补录分布列出；"
        "案例级滞后中位 2 天、90 分位 6 天、99 分位 22 天，负值 6 与 7 条，最小 −1,389 与 −364 天，最大 293 与 296 天，超 365 天 0 条，当日 33,008（6.64%）与 33,522（6.46%），同月 90.82% 与 90.66%，迟报 9.18% 与 9.34%，"
        "剔除日期异常后中位、90 分位与迟报不变，逐月最大滞后 2026 年从 1 月 296 天降至 10 月 28 天（2025 年 293 降至 30）；"
        "案例级整体 ND 行业 184,460（37.09%）与 196,328（37.84%）、关税 184,465 与 196,414、大组 205,480 与 219,278，"
        "限定 Gestione I 后关税 ND 79,519 与 87,465 逐项等于表级，差异来自 S 与 A 全部行 100% ND，整体 = I + S + A 精确相加（196,414 = 87,465 + 87,569 + 21,380），"
        "区域行业 ND 2026 年 25.34% 至 48.25%，关税 31.70% 至 49.37%，13 个区域上升 7 个下降，剔除 Lombardia 38.12% 与前三大区 38.51% 略高于 37.84%；"
        "半年表 2025 年 600,840，阳性 396,329（65.96%）与仅统计告知 101,915（16.96%）与阴性 85,904（14.30%）与审查中 16,692（2.78%），死亡 1,226（阳性 623），"
        "已赔付 316,786（52.72%），平均暂时失能 35.17 天，月度对全年差 103,499（17.23%）与死亡差 330（26.92%）；"
        "Eurostat ESAW 2008 至 2024 非致死 503,431 至 262,818（−47.79%），致死 780 至 482（−38.21%），D_GE4 399,689 至 217,466（−45.59%），"
        "INAIL 2025 对 ESAW 2024 量级比 2.29 与 2.54，女性份额 2008 22.54% 至 2024 27.69%，2020 年 323,683 与 42.05%；"
        "另有 8 项稳健性 R1 至 R8 与数字对账恒等式全部通过。"
        "③ 独立复核：_src/round029_italy/stage2/verify_it_stage2.py 以独立读取逻辑复算面板与源 PDF 文本与哈希，60 项检查 1,934 个单元格 0 失败，"
        "stage2_it_verify.json（9,560 字节，88892c990627dc06…）。_src/round029_italy/stage2/reconcile_stage2_it_docs.py 69 项对账 0 失败，"
        "stage2_it_numbers_reconciliation.json（6,374 字节，2d58ed4cf5ae4f77…）。"
        "④ 文档与门禁：结果.md（17,225 字节）、稳健性与外部对照.md（10,383）、数字对账.md（6,530）、创新性评估_阶段2.md（11,600，复评 38/40：研究空白 9、贡献增量 10、最接近 3 篇对比 9、最笨合理基准 10，"
        "阶段 2 补读 Campo 2020 PMC7589703 与 Di Blasi 2023 PMC9957348 开放全文，Marinaccio 2019 仅摘要）、阶段2判定.md（6,570，GO）五份新文档与既有数据字典、分析计划共 7 份全部 writing_check 通过、"
        "gate_text FAIL 0 与 WARN 0、writing-gate PASS（AI 率 37.1 至 46.2 low），stage2_it_gates_log.json（4,220 字节，4c58bd9e970d0313…）all_pass true；"
        "paper_quality_gate.py 14:02 对阶段 2 目录运行得 38/100 FAIL（缺 创新性评估.md、图件与门 B 对抗审稿报告，均为阶段 3 投稿前交付项，阶段 2 不据此投稿）；"
        "stage2_it_output_manifest.json（5,344 字节，cf227b90de08fbf6…）登记 29 件输出；看板 T-0086 已追加备注。"
        "未改阶段 1 全部文件、其他候选目录与稿件与投稿包、公开仓库、投稿锁与投稿台账已有条目、看板其他条目、PENDING.md、期刊登记表与退稿处理车道文件，未投稿，未上锁，未推飞书。"
        "下一步：新建 阶段3-B-意大利INAIL月度申报测量审计/ 与 _src/round029_italy/stage3/，先做在投锁复核与目标刊三问（录用率、审稿速度、门槛、APC）加 Aims & Scope 逐条对照定刊并核实至少 3 条本刊自引，"
        "再写英文主稿（跨层闭合、补录 187 与 167 两层分解、逐月右截断、ND 的 Gestione 限定解释、半年表漏斗与 ESAW 外部对照五条主线）、600 dpi 以上图件与图源登记、STROBE 清单与全量数字对账，"
        "门 B 不少于 3 家不同厂商独立对抗并复评 P0 清零，过门 A 逐页目检与门 C、公开仓库匿名回读一致、Cover Letter 与投稿包后投稿。"
        "每轮单次复测 Springer Nature 六入口与 JPH 投稿入口与 academic.oup.com 与 OEM 三页与 AJIM 入口与 SJWEH 与 E&H 官网；DSH-MailWatch 继续值守 AJIM-26-00634 与 bmjopen-2026-133135 与 oemed-2026-111700 与 JPH-26-2273 与 PHR-26-0928- 等在审稿。无新增硬阻塞。")

p = os.path.join(ROOT, "论文流水线", "PROGRESS.md")
t = open(p, encoding="utf-8").read()
marker = "完成 round-029 候选 2（P1/P2，意大利 INAIL 月度公开工作事故申报 2026-10-31 提取测量审计）阶段 2 数据准备、面板构建"
if marker in t:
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
add = ("；round-029 候选 2 意大利 INAIL 月度公开工作事故申报 2026-10-31 提取测量审计 阶段 2 完成："
       "7 个派生面板与 stage2_it_results.json，841 项断言 0 失败，独立复核 60 项检查与 1,934 单元格 0 失败，数字对账 69 项 0 失败；"
       "80/80 区域列闭合，快照补录差额 187 与 167 精确拆为九月层 97 与 91 加一至八月层 90 与 76，滞后中位 2 天 90 分位 6 天，"
       "表级与案例级 ND 差由 Gestione S 与 A 全部 ND 解释（限定 Gestione I 后 21.34% 逐项相等），半年表漏斗与 ESAW 量级比 2.29 与 2.54；"
       "创新性复评 38/40，判定 GO 进入阶段 3，paper_quality_gate 阶段 2 预期 FAIL（缺图件与门 B），未投稿未上锁。")
if "阶段 2 完成：7 个派生面板与 stage2_it_results.json" not in (t86.get("阻塞原因") or ""):
    t86["阻塞原因"] = (t86.get("阻塞原因") or "") + add
    t86["更新"] = board.now()
    board.write_tasks(text, tasks)
    board.audit("T-0086 ｜ 备注追加 round-029 候选 2 意大利 INAIL 阶段 2 完成（841 断言 0 失败，复核 1934 单元格 0 失败，创新性 38/40，GO 阶段 3）")
    print("board updated")
else:
    print("board already present")
