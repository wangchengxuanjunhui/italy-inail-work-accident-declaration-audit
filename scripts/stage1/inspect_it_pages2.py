# -*- coding: utf-8 -*-
import os, re

BASE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(BASE, "_cache")

for fn in ["it_storici_infortuni.html", "it_tabelle_semestrali.html"]:
    t = open(os.path.join(C, fn), encoding="utf-8", errors="ignore").read()
    print("=" * 20, fn, len(t))
    # look for file links
    links = re.findall(r'href=["\']([^"\']+)["\']', t)
    seen = set()
    for l in links:
        if any(k in l.lower() for k in ["opendata_files", ".pdf", ".xls", ".csv", ".zip", "stor", "semestr", "allegat", "download"]):
            if l not in seen:
                seen.add(l)
                print("  ", l[:220])
    # look for text snippets around "dati storici"
    for m in re.finditer(r"(?i)storic|semestral|primo semestre|gennaio[- ]giugno", t):
        s = max(0, m.start() - 80)
        snippet = re.sub(r"<[^>]+>", " ", t[s:m.start() + 200])
        snippet = re.sub(r"\s+", " ", snippet).strip()
        if len(snippet) > 20:
            print("  TXT:", snippet[:220])
            break
