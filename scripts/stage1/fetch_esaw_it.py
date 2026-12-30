# -*- coding: utf-8 -*-
"""Fetch Eurostat ESAW Italy data (external comparison) + freeze manifest-ready meta."""
import os, json, urllib.request, ssl, hashlib, time

BASE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(BASE, "_cache")
os.makedirs(C, exist_ok=True)
UA = "Mozilla/5.0 (research data fetch; round029-it-stage1)"

EUROSTAT = {
    "esaw_hsw_n2_01_it.json": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_01?format=JSON&lang=EN&geo=IT",
    "esaw_hsw_n2_02_it.json": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_02?format=JSON&lang=EN&geo=IT",
    "esaw_hsw_mi01_it.json": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_mi01?format=JSON&lang=EN&geo=IT",
}
meta = {}
for fn, url in EUROSTAT.items():
    dst = os.path.join(C, fn)
    if os.path.exists(dst) and os.path.getsize(dst) > 100:
        print("reuse", fn)
    else:
        try:
            t0 = time.time()
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
                st = r.status
            open(dst, "wb").write(data)
            print("OK", fn, st, len(data), round(time.time() - t0, 1))
            time.sleep(1)
        except Exception as e:
            print("ERR", fn, repr(e)[:200])
            continue
    d = json.load(open(dst, encoding="utf-8"))
    meta[fn] = {"bytes": os.path.getsize(dst), "sha256": hashlib.sha256(open(dst, "rb").read()).hexdigest(),
                "updated": d.get("updated"), "label": d.get("label"),
                "dimensions": {k: len(v["category"]["index"]) for k, v in d.get("dimension", {}).items()}}
    print(fn, meta[fn]["updated"], meta[fn]["dimensions"])
json.dump(meta, open(os.path.join(C, "_fetch_meta_esaw_it.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
