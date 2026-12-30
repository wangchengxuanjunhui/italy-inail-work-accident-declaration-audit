# -*- coding: utf-8 -*-
"""Probe INAIL API region name handling (single attempts, small responses read limited)."""
import os, json, ssl, time, urllib.request, urllib.parse

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "_probe")
os.makedirs(OUT, exist_ok=True)
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/158.0", "Accept": "application/json,*/*"}
base = "https://dati.inail.it/api/OpenData/DatiConCadenzaMensileInfortuni"

names = ["Emilia Romagna", "Friuli Venezia Giulia", "Valle d'Aosta", "Trentino Alto Adige", "Trento", "Bolzano", "Emilia-Romagna"]
res = {}
for nm in names:
    q = {"Regione": nm, "AnnoAccadimento": "2026", "MeseAccadimento": "10"}
    u = base + "?" + urllib.parse.urlencode(q)
    t0 = time.time()
    try:
        req = urllib.request.Request(u, headers=UA)
        with urllib.request.urlopen(req, timeout=45, context=ctx) as r:
            b = r.read(4000)
            st = r.status
        head = b[:200].decode("utf-8", "ignore").replace("\n", " ")[:160]
        res[nm] = {"status": st, "head": head, "sec": round(time.time() - t0, 1)}
        print(nm, "->", st, head[:120])
    except Exception as e:
        msg = ""
        try:
            msg = e.read().decode("utf-8", "ignore")[:200]
        except Exception:
            pass
        res[nm] = {"error": repr(e)[:120], "body": msg, "sec": round(time.time() - t0, 1)}
        print(nm, "ERR", repr(e)[:100], msg[:120])
    time.sleep(0.8)

json.dump(res, open(os.path.join(OUT, "probe_regions.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
