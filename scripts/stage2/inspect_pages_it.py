# -*- coding: utf-8 -*-
import re, os, json

C = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage1\_cache"
for fn in ["it_inail_openapi.html", "it_storici_infortuni.html", "it_tabelle_mensili.html", "it_tabelle_semestrali.html"]:
    p = os.path.join(C, fn)
    s = open(p, encoding="utf-8", errors="ignore").read()
    print("=====", fn, len(s))
    for kw in ["DatiConCadenzaMensileInfortuni", "MeseAccadimento", "AnnoAccadimento", "storico", "Storico", "archivio", "Archivio"]:
        idx = [m.start() for m in re.finditer(kw, s, flags=re.I)]
        print("  ", kw, len(idx))
        for i in idx[:2]:
            txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s[max(0, i - 200):i + 300]))
            print("      ...", txt[:350])
    # all links containing opendata_files
    links = sorted(set(re.findall(r'https?://[^"\'\s<>]+?\.(?:pdf|xls|xlsx|csv|json)', s, flags=re.I)))
    print("  file links:", len(links))
    for u in links[:40]:
        print("     ", u[:200])
