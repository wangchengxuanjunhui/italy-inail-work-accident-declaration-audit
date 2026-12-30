# -*- coding: utf-8 -*-
import re, os

C = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage1\_cache"
for fn in ["it_inail_openapi.html", "it_inail_infortuni_page.html", "it_tabelle_mensili.html"]:
    s = open(os.path.join(C, fn), encoding="utf-8", errors="ignore").read()
    for kw in ["Emilia", "Friuli", "Valle", "Trentino", "Regione=", "Regione", "descrizione regione", "Descrizione"]:
        idx = [m.start() for m in re.finditer(kw, s, flags=re.I)]
        if idx:
            print(fn, kw, len(idx))
            for i in idx[:2]:
                print("   ", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s[max(0, i - 150):i + 250]))[:300])
