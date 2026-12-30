# -*- coding: utf-8 -*-
"""Fetch INAIL historical data page + semi-annual tables page for stage 1."""
import os, urllib.request, ssl, json, hashlib, time

BASE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(BASE, "_cache")
os.makedirs(C, exist_ok=True)
ctx = ssl.create_default_context()
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0 Safari/537.36"

urls = {
    "it_storici_infortuni.html": "https://dati.inail.it/portale/it/gli-open-data-inail/dati-storici/infortuni-sul-lavoro.html",
    "it_tabelle_semestrali.html": "https://dati.inail.it/portale/it/tabelle/tabelle-infortuni-sul-lavoro-con-cadenza-semestrale.html",
    "it_tabelle_mensili.html": "https://dati.inail.it/portale/it/tabelle/tabelle-infortuni-sul-lavoro-con-cadenza-mensile.html",
}
meta = {}
for fn, url in urls.items():
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=40, context=ctx) as r:
            data = r.read()
            status = r.status
        open(os.path.join(C, fn), "wb").write(data)
        meta[fn] = {"url": url, "status": status, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "sec": round(time.time() - t0, 2)}
        print("OK", fn, status, len(data), meta[fn]["sec"])
    except Exception as e:
        meta[fn] = {"url": url, "error": str(e)}
        print("ERR", fn, e)
    time.sleep(1)
json.dump(meta, open(os.path.join(C, "_fetch_meta_pages.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
