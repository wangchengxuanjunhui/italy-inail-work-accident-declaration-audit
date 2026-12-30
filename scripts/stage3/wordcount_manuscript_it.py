# -*- coding: utf-8 -*-
import re, sys
p = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-意大利INAIL月度申报测量审计\Manuscript_draft_v0.1.md"
t = open(p, encoding="utf-8").read()

def wc(s):
    s = re.sub(r"\*\*|\*|#|>|\|", " ", s)
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-\.]*", s))

m = re.search(r"## Abstract\n(.*?)\n\*\*Key words:", t, re.S)
print("abstract words:", wc(m.group(1)))
m = re.search(r"## Key Message\n(.*?)\n## Introduction", t, re.S)
print("key message words:", wc(m.group(1)))
m = re.search(r"## Introduction\n(.*?)\n## Acknowledgements", t, re.S)
body = m.group(1)
print("main text words (Intro..Discussion):", wc(body))
for p2 in re.split(r"\n(?=## )", body):
    title = p2.strip().split("\n")[0][:70]
    print("  ", title, wc(p2))
# count tables
m = re.search(r"## Tables\n(.*)", t, re.S)
print("tables words:", wc(m.group(1)) if m else 0)
