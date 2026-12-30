# -*- coding: utf-8 -*-
"""Stage 2 probe for Italy INAIL: check cached page links + live API reachability."""
import os, re, json, ssl, time, urllib.request, urllib.parse

BASE = os.path.dirname(os.path.abspath(__file__))
S1 = os.path.abspath(os.path.join(BASE, "..", "stage1", "_cache"))
OUT = os.path.join(BASE, "_probe")
os.makedirs(OUT, exist_ok=True)

# 1) links in cached monthly tables page
for fn in ["it_tabelle_mensili.html", "it_tabelle_semestrali.html", "it_inail_infortuni_page.html", "it_storici_infortuni.html"]:
    p = os.path.join(S1, fn)
    if not os.path.exists(p):
        continue
    s = open(p, encoding="utf-8", errors="ignore").read()
    hrefs = re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', s, flags=re.S)
    print("==", fn, "links", len(hrefs))
    seen = set()
    for u, t in hrefs:
        tt = re.sub(r"<[^>]+>", " ", t)
        tt = re.sub(r"\s+", " ", tt).strip()
        key = (u, tt)
        if key in seen:
            continue
        seen.add(key)
        low = (u + " " + tt).lower()
        if any(k in low for k in ["mensile", "semestrale", ".pdf", ".xls", "storic", "opendata", "dati.", "download"]):
            print("  ", u[:180], "|", tt[:90])

# 2) live API probe (single attempts)
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/158.0", "Accept": "application/json,*/*"}
base = "https://dati.inail.it/api/OpenData/DatiConCadenzaMensileInfortuni"
results = {}
tests = [
    ("lombardia_2026_09", {"Regione": "Lombardia", "AnnoAccadimento": "2026", "MeseAccadimento": "9"}),
    ("lombardia_2026_01", {"Regione": "Lombardia", "AnnoAccadimento": "2026", "MeseAccadimento": "1"}),
    ("lombardia_2025_10", {"Regione": "Lombardia", "AnnoAccadimento": "2025", "MeseAccadimento": "10"}),
]
for name, q in tests:
    u = base + "?" + urllib.parse.urlencode(q)
    t0 = time.time()
    try:
        req = urllib.request.Request(u, headers=UA)
        with urllib.request.urlopen(req, timeout=90, context=ctx) as r:
            b = r.read()
            st = r.status
        j = json.loads(b)
        rows = j.get("DatiConCadenzaMensileInfortuni", [])
        results[name] = {"status": st, "bytes": len(b), "rows": len(rows), "sec": round(time.time() - t0, 1)}
        print("API", name, st, len(b), "rows", len(rows), round(time.time() - t0, 1))
    except Exception as e:
        results[name] = {"error": repr(e)[:200], "sec": round(time.time() - t0, 1)}
        print("API ERR", name, repr(e)[:160])
    time.sleep(0.8)

json.dump(results, open(os.path.join(OUT, "probe_api_results.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
