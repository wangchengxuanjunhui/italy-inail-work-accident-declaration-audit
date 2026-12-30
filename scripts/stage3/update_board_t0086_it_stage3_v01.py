# -*- coding: utf-8 -*-
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts")
import board

text = board.read_text()
tasks = board.parse_tasks(text)
t = board.find(tasks, "T-0086")
add = ("；round-029 候选 2 意大利 INAIL 月度申报测量审计 阶段 3 v0.1 英文主稿与数字对账完成"
       "（主稿 283 行 3,402 词摘要 235 词 Key Message 80 词表 4 文献 23 与 E&H 自引 5 条，STROBE 33/34，补充表 S1 至 S7，"
       "数字对账 82/82，六份文档三项门禁全过，paper_quality_gate 78/100 属无图无门 B 预期，下一步 600 dpi 图件与 v0.2，未投稿未上锁）")
if add not in t["阻塞原因"]:
    t["阻塞原因"] = (t["阻塞原因"] or "") + add
    t["更新"] = board.now()
    board.write_tasks(text, tasks)
    board.audit("T-0086 ｜ 备注追加 round-029 候选 2 意大利 INAIL 阶段 3 v0.1 英文主稿")
    print("updated")
else:
    print("already present")
print(t["阻塞原因"][-240:])
