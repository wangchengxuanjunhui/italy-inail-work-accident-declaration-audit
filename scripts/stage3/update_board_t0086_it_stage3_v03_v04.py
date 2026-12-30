# -*- coding: utf-8 -*-
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts")
import board

text = board.read_text()
tasks = board.parse_tasks(text)
t = board.find(tasks, "T-0086")
add = ("；round-029 候选 2 意大利 INAIL 月度申报测量审计 阶段 3 门 B v1 三厂商加智谱轻量复核（P0 成立 0，P1 7 组裁决）与 v0.3 与门 B v2 三家复评（DeepSeek 与 Qwen 与 Seed 新厂商，P0 清零）与 v0.4 完成"
       "（v0.3 43,493 字节 v0.4 43,587 字节，摘要 249 词 Key Message 93 词正文 3,493 词，STROBE v4 33/34，数字对账 136/136，十份文档门禁全过，paper_quality_gate 100/100 PASS，下一步门 A 与门 C 与公开仓库与投稿包与投稿，未投稿未上锁）")
if add not in t["阻塞原因"]:
    t["阻塞原因"] = (t["阻塞原因"] or "") + add
    t["更新"] = board.now()
    board.write_tasks(text, tasks)
    board.audit("T-0086 ｜ 备注追加 round-029 候选 2 意大利 INAIL 阶段 3 门 B v1/v2 与 v0.4")
    print("updated")
else:
    print("already present")
print(t["阻塞原因"][-240:])
