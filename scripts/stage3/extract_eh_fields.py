# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

D = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-意大利INAIL月度申报测量审计")
t = (D / "Manuscript_draft_v0.4.md").read_text(encoding="utf-8")
title = t.splitlines()[0].lstrip("# ").strip()
m = re.search(r"## Abstract\n\n(.*?)\n\n\*\*Key words:\*\*\s*(.*?)\n", t, re.S)
abstract_raw = m.group(1)
keywords_line = m.group(2)
abstract = re.sub(r"\*\*", "", abstract_raw)
abstract_inline = " ".join(" ".join(p.split()) for p in abstract.split("\n\n"))
kw = [k.strip() for k in keywords_line.split(";") if k.strip()]
m2 = re.search(r"## Acknowledgements\n\n(.*?)\n\n## Funding", t, re.S)
ack = " ".join(m2.group(1).split())
m3 = re.search(r"## Key Message\n\n(.*?)\n\n## Introduction", t, re.S)
km = " ".join(m3.group(1).split())


def wc(s):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-\.]*", s))


print("title", title)
print("title word count", len(title.split()))
print("abstract wc", wc(abstract), "split", len(abstract.split()), "parts", len(abstract.split("\n\n")))
print("abstract inline split", len(abstract_inline.split()), "wc", wc(abstract_inline))
print("keywords", kw)
print("ack", len(ack), ack[:120])
print("key message words", len(km.split()), wc(km))
print("running title", "Italian work accident declaration audit", len("Italian work accident declaration audit"))
out = {
    "title": title,
    "abstract_inline": abstract_inline,
    "abstract_parts": abstract.split("\n\n"),
    "keywords": kw,
    "ack": ack,
    "key_message": km,
}
(D / "_eh_fields.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("saved")
