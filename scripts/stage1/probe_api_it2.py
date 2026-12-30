# -*- coding: utf-8 -*-
"""Probe more INAIL API region/month combinations."""
import os, json, ssl, urllib.request, urllib.parse, time
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(BASE, "_cache")
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/158.0", "Accept": "application/json,*/*"}
base = "https://dati.inail.it/api/OpenData/DatiConCadenzaMensileInfortuni"

queries = [
    ("lazio_2026_09", {"Regione": "Lazio", "AnnoAccadimento": "2026", "MeseAccadimento": "9"}),
    ("veneto_2026_10", {"Regione": "Veneto", "AnnoAccadimento": "2026", "MeseAccadimento": "10"}),
    ("campania_2026_10", {"Regione": "Campania", "AnnoAccadimento": "2026", "MeseAccadimento": "10"}),
    ("piemonte_2026_10", {"Regione": "Piemonte", "AnnoAccadimento": "2026", "MeseAccadimento": "10"}),
    ("lombardia_2025_10", {"Regione": "Lombardia", "AnnoAccadimento": "2025", "MeseAccadimento": "10"}),
]
for name, q in queries:
    u = base + "?" + urllib.parse.urlencode(q)
    t0 = time.time()
    try:
        req = urllib.request.Request(u, headers=UA)
        with urllib.request.urlopen(req, timeout=120, context=ctx) as r:
            b = r.read()
        j = json.loads(b)
        rows = j.get("DatiConCadenzaMensileInfortuni", [])
        print(name, "OK", len(b), "rows", len(rows), round(time.time() - t0, 1))
        if rows:
            print("  rilev", Counter(x.get("DataRilevazione") for x in rows).most_common(2),
                  "protocollo", Counter((x.get("DataProtocollo") or "")[3:] for x in rows).most_common(4))
        open(os.path.join(C, name + ".json"), "wb").write(b)
    except Exception as e:
        body = ""
        try:
            body = e.read().decode("utf-8", "ignore")[:300]
        except Exception:
            pass
        print(name, "ERR", repr(e)[:150], body)
    time.sleep(1)
