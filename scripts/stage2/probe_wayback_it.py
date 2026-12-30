# -*- coding: utf-8 -*-
"""Probe Wayback CDX for archived INAIL monthly PDF snapshots (single queries)."""
import os, json, ssl, time, urllib.request, urllib.parse

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "_probe")
os.makedirs(OUT, exist_ok=True)
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/158.0"}

def get(url, timeout=40):
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            b = r.read()
            return {"status": r.status, "bytes": len(b), "sec": round(time.time() - t0, 1), "body": b.decode("utf-8", "ignore")}
    except Exception as e:
        return {"error": repr(e)[:200], "sec": round(time.time() - t0, 1)}

res = {}
q = urllib.parse.quote("dati.inail.it/opendata_files/downloads/daticoncadenzamensileinfortuni/*", safe="")
u = f"https://web.archive.org/cdx/search/cdx?url={q}&output=json&filter=statuscode:200&collapse=urlkey&limit=80"
r = get(u)
res["cdx_monthly_files"] = {k: v for k, v in r.items() if k != "body"}
if "body" in r:
    res["cdx_monthly_files"]["body"] = r["body"][:4000]
    print("CDX:", r["status"], len(r["body"]))
    print(r["body"][:1200])
else:
    print("CDX ERR:", r)

# also probe the monthly tables page snapshots (list of captures) - only if cdx reachable
if "status" in res["cdx_monthly_files"]:
    u2 = "https://web.archive.org/cdx/search/cdx?url=dati.inail.it/portale/it/tabelle/tabelle-infortuni-sul-lavoro-con-cadenza-mensile.html&output=json&filter=statuscode:200&fl=timestamp,original&limit=40"
    r2 = get(u2)
    res["cdx_monthly_page"] = {k: v for k, v in r2.items() if k != "body"}
    if "body" in r2:
        res["cdx_monthly_page"]["body"] = r2["body"][:3000]
        print("PAGE CDX:", r2["status"], len(r2["body"]))
        print(r2["body"][:1000])
    else:
        print("PAGE CDX ERR:", r2)

json.dump(res, open(os.path.join(OUT, "probe_wayback.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
