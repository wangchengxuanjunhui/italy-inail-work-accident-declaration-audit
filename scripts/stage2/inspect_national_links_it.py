# -*- coding: utf-8 -*-
import os, re

C = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage1\_cache"
s = open(os.path.join(C, "it_inail_infortuni_page.html"), encoding="utf-8", errors="ignore").read()
links = sorted(set(re.findall(r'href="([^"]+)"', s)))
print("total links", len(links))
for l in links:
    if any(k in l.lower() for k in ["zip", "csv", "download", "daticoncadenzamensile", "dataset/infortuni"]):
        print(l[:220])
# find text around "Scarica file"
txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))
for m in re.finditer("Scarica file", txt):
    i = m.start()
    print("...", txt[max(0, i - 200):i + 200][:400])
