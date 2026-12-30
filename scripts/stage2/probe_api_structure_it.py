# -*- coding: utf-8 -*-
import json, os, ssl, time, urllib.request, urllib.parse

S1 = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage1\_cache"
j = json.load(open(os.path.join(S1, "inail_api_lombardia_2026_10.json"), encoding="utf-8"))
print("top keys:", list(j.keys()))
rows = j.get("DatiConCadenzaMensileInfortuni", [])
print("rows", len(rows))
if rows:
    r = rows[0]
    print("fields:", sorted(r.keys()))
    for k in sorted(r.keys()):
        print("  ", k, "=", repr(r.get(k))[:80])

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/158.0", "Accept": "application/json,*/*"}
base = "https://dati.inail.it/api/OpenData/DatiConCadenzaMensileInfortuni"

# small probes for month availability / params
tests = [
    ("no_params_head", None),
    ("lombardia_2024_10", {"Regione": "Lombardia", "AnnoAccadimento": "2024", "MeseAccadimento": "10"}),
    ("lombardia_2026_08", {"Regione": "Lombardia", "AnnoAccadimento": "2026", "MeseAccadimento": "8"}),
    ("lombardia_2025_09", {"Regione": "Lombardia", "AnnoAccadimento": "2025", "MeseAccadimento": "9"}),
    ("molise_2026_10", {"Regione": "Molise", "AnnoAccadimento": "2026", "MeseAccadimento": "10"}),
    ("sicilia_2026_10", {"Regione": "Sicilia", "AnnoAccadimento": "2026", "MeseAccadimento": "10"}),
]
res = {}
for name, q in tests:
    u = base if q is None else base + "?" + urllib.parse.urlencode(q)
    t0 = time.time()
    try:
        req = urllib.request.Request(u, headers=UA)
        with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
            b = r.read(200000)
            st = r.status
        res[name] = {"url": u, "status": st, "first_bytes": len(b), "sec": round(time.time() - t0, 1), "head": b[:120].decode("utf-8", "ignore")}
        print(name, st, len(b), res[name]["head"][:100])
    except Exception as e:
        res[name] = {"url": u, "error": repr(e)[:200], "sec": round(time.time() - t0, 1)}
        print(name, "ERR", repr(e)[:160])
    time.sleep(1.0)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_probe", "probe_api_structure.json")
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
