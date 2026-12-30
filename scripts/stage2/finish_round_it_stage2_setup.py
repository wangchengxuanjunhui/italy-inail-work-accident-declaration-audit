# -*- coding: utf-8 -*-
import sys, os, json, datetime
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\Users\ThinkBook\Desktop\MyAIWork"
sys.path.insert(0, os.path.join(ROOT, "_ops", "scripts"))
import board

now = datetime.datetime.now()
ts = now.strftime("%Y-%m-%d %H:%M")
hm = now.strftime("%H:%M")

line = (f"- {ts} ｜ 论文流水线轮次（自动事件）A 车道：{hm} 本地单次复测门户，Springer Nature 六入口为 1 个 HTTP 200"
        "（bmcpublichealth.biomedcentral.com 14.06 秒）、4 个 HTTP 404（submission.springernature.com、submission.nature.com、"
        "www.springernature.com、jomtjournal.biomedcentral.com）与 1 个超时（link.springer.com/journal/10694 15.45 秒），"
        "外部故障未缓解，按不无限重试原则未多路径空转、未重复推飞书、未投稿、未上锁，Frontiers 200（1.05 秒），"
        "ScholarOne bmjopen 200（5.66 秒）、oemed 200（0.71 秒）、jpubh 超时（15.29 秒）、sjweh 200（0.64 秒），"
        "JPH 200（13.28 秒），academic.oup.com/jpubhealth 403（0.80 秒），OEM 三页均 403（0.69、0.94、0.73 秒），"
        "AJIM 200（0.81 秒），SJWEH 官网 200（0.90 秒），Epidemiology and Health 200（0.45 秒），"
        "结果存 阶段2-B-意大利INAIL月度申报测量审计/portal_retest_stage2_it_round_20261230_1348.json（4,479 字节，SHA-256 7c7d5ba455a53652…）。"
        "按上一轮下一步启动 round-029 候选 2（P1/P2，意大利 INAIL 月度公开工作事故申报 2026-10-31 提取测量审计）阶段 2 数据准备与冻结："
        "① 新建 阶段2-B-意大利INAIL月度申报测量审计/ 与 _src/round029_italy/stage2/，阶段 1 冻结 15 件源哈希复核 15/15 一致。"
        "② 新增数据：自 INAIL OpenData 各区域月度数据集页下载 20 个区域月度 CSV ZIP（含 2025 与 2026 两个提取块 "
        "DataRilevazione 31/10/2025 与 31/10/2026，另 Altro ZIP 0 行），合计 23.9 MB，解压后 1,016,227 行"
        "（2025 年 497,341 行、2026 年 518,886 行，均与全国 B1 对应当年累计列精确相等）；20 个区域与全国 B1.2 四列"
        "（2025 年 10 月、2026 年 10 月、2025 年 1 至 10 月、2026 年 1 至 10 月）逐项相等 0 不匹配，"
        "Trentino Alto Adige ZIP 等于全国 Bolzano-Bozen 加 Trento（2026 年 10 月 1,373 加 795 等于 2,168，"
        "2026 年累计 13,063 加 7,350 等于 20,413），Non Determinato 四列为 0；区域 ZIP 合计的 2026 年 10 月 55,130、"
        "2025 年 10 月 56,161、2026 年性别 F 187,981 与 M 330,905、方式 N 430,447 与 S 88,439、DataMorte 死亡 951 与 896 "
        "与全国 B1、B1.4、B2 精确相等；月度序列 2026 年 1 至 10 月为 47,428、50,573、58,356、53,847、58,137、52,245、"
        "51,841、36,780、54,549、55,130，2025 年 46,691、48,182、53,885、48,519、57,001、50,119、49,735、34,587、"
        "52,461、56,161。③ 快速核对 build_stage2_it_quickcheck.py 12 项断言全部通过（stage2_it_zip_checks.json，"
        "3,660 字节，SHA-256 315511ff92490873…）；口径差额记录为 ZIP 中事故在 1 至 9 月且 DataProtocollo 在 10 月的"
        "案件数 2026 年 6,064 与 2025 年 5,464，较两期快照差额 5,877 与 5,297 多 187 与 167，9 月同月申报 2026 年 "
        "48,777 较 9 月快照 9 月单月 48,874 少 97、2025 年 47,241 较 47,332 少 91，10 月 55,130 与 56,161 完全相等；"
        "lag 中位 2 天与 P90 6 天（两年），负 lag 2025 年 6 条与 2026 年 7 条（最小 −1,389 与 −364 天）、"
        "最大 293 与 296 天；整体 ND 份额 2026 年行业 196,328（37.84%）、关税管理 196,414（37.85%）、大组 219,278（42.26%），"
        "2025 年 184,460（37.09%）、184,465（37.09%）、205,480（41.32%）。④ 采集边界：API 仅 2026-10 与 2025-10 返回 200，"
        "2026-01/08/09、2025-09、2024-10 均 500，带空格区域名报 Descrizione Regione errata；Wayback CDX 单次 21 秒超时"
        "未取得历史快照；历史月 PDF 404 已记录。⑤ 产出：数据字典.md（13,014 字节，SHA-256 a91fec1747aa471c…）与 "
        "分析计划.md（9,718 字节，SHA-256 2eea173f0627a989…）"
        "含 6 个研究问题、10 条主指标口径、5 项预设主分析、8 项稳健性（含 ESAW 外部对照）与 GO/NO-GO 规则；"
        "stage2_it_source_manifest.json 36 件（15 件阶段 1 加 21 件阶段 2，54,866,348 字节，SHA-256 e811583be85bad5c…）；"
        "两文档 writing_check 通过、gate_text FAIL 0 与 WARN 0、writing-gate PASS（AI 率 38.1 与 45.4 low），"
        "stage2_it_setup_gates.json（1,372 字节，SHA-256 686a8cb71aac8565…）all_pass true。"
        "未改阶段 1 全部文件与其他候选目录与投稿包与公开仓库、投稿锁与投稿台账已有条目、看板其他条目、PENDING.md、"
        "期刊登记表与退稿处理车道文件，未投稿，未上锁，未推飞书。"
        "下一步：写 build_it_stage2_panel.py 离线读取 15 件阶段 1 源与 20 个区域 ZIP，产出 7 个派生面板 CSV、"
        "stage2_it_results.json 与 stage2_it_check.json（5 项主分析加 8 项稳健性，含跨层闭合、两期快照与 ZIP 补录双路径、"
        "逐月滞后与右截断、20 区域 ND 分层与 Gestione 限定、审批漏斗与 ESAW 量级对照），再写 verify_it_stage2.py 独立复核，"
        "写 结果.md、稳健性与外部对照.md、数字对账.md、创新性评估_阶段2.md 与 阶段2判定.md，重过三项文档门禁与 paper_quality_gate.py；"
        "随后进入阶段 3 定刊（未在投候选刊 Aims & Scope 逐条对照与自引 ≥3 预核）、英文主稿、图件、门 A/B/C、公开仓库与投稿。"
        "每轮单次复测 Springer Nature 六入口与 JPH 投稿入口与 academic.oup.com 与 OEM 三页与 AJIM 入口与 SJWEH 与 E&H 官网；"
        "DSH-MailWatch 继续值守 AJIM-26-00634 与 bmjopen-2026-133135 与 oemed-2026-111700 与 JPH-26-2273 与 PHR-26-0928- 等在审稿。"
        "无新增硬阻塞。")

p = os.path.join(ROOT, "论文流水线", "PROGRESS.md")
t = open(p, encoding="utf-8").read()
if "启动 round-029 候选 2（P1/P2，意大利 INAIL 月度公开工作事故申报 2026-10-31 提取测量审计）阶段 2 数据准备与冻结" in t:
    print("PROGRESS line already present")
else:
    with open(p, "a", encoding="utf-8") as f:
        if not t.endswith("\n"):
            f.write("\n")
        f.write(line + "\n")
    print("PROGRESS appended, len", len(line))

text = board.read_text()
tasks = board.parse_tasks(text)
t86 = board.find(tasks, "T-0086")
add = ("；round-029 候选 2 意大利 INAIL 月度公开工作事故申报测量审计 阶段 2 数据准备与冻结完成："
       "20 个区域月度 CSV ZIP 下载 23.9 MB、1,016,227 行（2025 年 497,341、2026 年 518,886），"
       "与全国 B1.2 四列 20 区域 0 不匹配，性别、方式、死亡、10 月单月精确闭合；"
       "口径差额（ZIP 10 月补录 6,064/5,464 对快照 5,877/5,297 差 187/167，9 月同月 48,777 对 48,874 差 97）；"
       "数据字典与分析计划（6 研究问题、10 口径、5 主分析、8 稳健性）三项门禁全过，未投稿未上锁。")
if add not in (t86.get("阻塞原因") or ""):
    t86["阻塞原因"] = (t86.get("阻塞原因") or "") + add
    t86["更新"] = board.now()
    board.write_tasks(text, tasks)
    board.audit("T-0086 ｜ 备注追加 round-029 候选 2 意大利 INAIL 阶段 2 数据准备与冻结（36 件源清单，两文档门禁全过）")
    print("board updated")
else:
    print("board already present")
