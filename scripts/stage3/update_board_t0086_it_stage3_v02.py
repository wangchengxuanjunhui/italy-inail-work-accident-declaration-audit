# -*- coding: utf-8 -*-
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts")
import board

text = board.read_text()
tasks = board.parse_tasks(text)
t = board.find(tasks, "T-0086")
add = ("；round-029 候选 2 意大利 INAIL 月度申报测量审计 阶段 3 v0.2 图件与主稿嵌图与数字对账完成"
       "（两幅 600 dpi 图 3900×8520 与图源 CSV 198 与 156 行与独立核验 55/55，主稿 v0.2 293 行 3,422 词摘要 235 词表 4 图 2 文献 23 与 E&H 自引 5 条，"
       "STROBE 33/34，数字对账 111/111，七份文档三项门禁全过，paper_quality_gate 92/100 仅缺门 B 为预期，下一步门 B 三家厂商对抗审稿，未投稿未上锁）")
if add not in t["阻塞原因"]:
    t["阻塞原因"] = (t["阻塞原因"] or "") + add
    t["更新"] = board.now()
    board.write_tasks(text, tasks)
    board.audit("T-0086 ｜ 备注追加 round-029 候选 2 意大利 INAIL 阶段 3 v0.2 图件与主稿嵌图")
    print("updated")
else:
    print("already present")
print(t["阻塞原因"][-240:])
