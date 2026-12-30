# -*- coding: utf-8 -*-
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts")
import board

text = board.read_text()
tasks = board.parse_tasks(text)
t = board.find(tasks, "T-0086")
add = ("；round-029 候选 2 意大利 INAIL 月度申报测量审计 阶段 3 启动"
       "（新建阶段 3 目录，门户复测 Springer Nature 六入口 2 个 200 与 4 个 404，锁 78 条 locked 66 released 12 意大利 0 命中，"
       "定刊首选 Epidemiology and Health 与备选 WORK 与保底 Medicine (Baltimore)，E&H 5 条与 WORK 3 条本刊自引 8/8 VERIFIED 与 0 changed，"
       "创新性复评 38/40，三份文档门禁全过，paper_quality_gate 64/100 属开场预期，未投稿未上锁）")
if add not in t["阻塞原因"]:
    t["阻塞原因"] = (t["阻塞原因"] or "") + add
    t["更新"] = board.now()
    board.write_tasks(text, tasks)
    board.audit("T-0086 ｜ 备注追加 round-029 候选 2 意大利 INAIL 阶段 3 启动")
    print("updated")
else:
    print("already present")
print(t["阻塞原因"][-240:])
