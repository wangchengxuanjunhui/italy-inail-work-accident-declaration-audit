# -*- coding: utf-8 -*-
"""Probe INAIL OpenData API for multiple accident months and regions."""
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
    ("lombardia_2026_09", {"Regione": "Lombardia", "AnnoAccadimento": "2026", "MeseAccadimento": "9"}),
    ("lazio_2026_10", {"Regione": "Lazio", "AnnoAccadimento": "2026", "MeseAccadimento": "10"}),
]
for name, q in queries:
    u = base + "?" + urllib.parse.urlencode(q)
    t0 = time.time()
    try:
        req = urllib.request.Request(u, headers=UA)
        with urllib.request.urlopen(req, timeout=120, context=ctx) as r:
            b = r.read()
        print(name, "OK", len(b), round(time.time() - t0, 1))
        j = json.loads(b)
        rows = j.get("DatiConCadenzaMensileInfortuni", [])
        print("  rows", len(rows), "keys", list(j.keys())[:5])
        if rows:
            r0 = rows[0]
            print("  sample", {k: r0.get(k) for k in ["DataRilevazione", "DataAccadimento", "DataProtocollo", "Regione", "ModalitaAccadimento"]})
            print("  DataRilevazione", Counter(x.get("DataRilevazione") for x in rows).most_common(3))
            print("  DataAccadimento month", Counter((x.get("DataAccadimento") or "")[3:] for x in rows).most_common(3))
            print("  DataProtocollo month", Counter((x.get("DataProtocollo") or "")[3:] for x in rows).most_common(5))
            print("  Grado", Counter(x.get("Grado") for x in rows).most_common(3))
            print("  CodiceRegione", Counter(x.get("Regione") for x in rows).most_common(3))
        open(os.path.join(C, name + "_probe.json"), "wb").write(b)
    except Exception as e:
        print(name, "ERR", repr(e)[:200])
    time.sleep(1)
