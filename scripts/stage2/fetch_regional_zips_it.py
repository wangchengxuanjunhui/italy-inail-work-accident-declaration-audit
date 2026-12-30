# -*- coding: utf-8 -*-
"""Fetch INAIL monthly CSV ZIPs for all regions (2025-2026, data as of 31 Oct 2026).

Stage-2 data expansion for round-029 candidate 2 (Italy INAIL monthly measurement audit).
Downloads one CSV ZIP per regional dataset page, records URL/size/sha256.
"""
import os, re, io, json, ssl, time, hashlib, zipfile, urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "_cache_pages")
ZIPS = os.path.join(BASE, "_cache_zip")
os.makedirs(PAGES, exist_ok=True)
os.makedirs(ZIPS, exist_ok=True)

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/158.0"}

slugs = ["abruzzo", "basilicata", "calabria", "campania", "emiliaromagna", "friulineziagiulia",
         "friuliveneziagiulia", "lazio", "liguria", "lombardia", "marche", "molise", "piemonte",
         "puglia", "sardegna", "sicilia", "toscana", "trentinoaltoadige", "umbria", "valledaosta",
         "veneto", "altro"]
slugs = list(dict.fromkeys(slugs))


def fetch(url, timeout=120, limit=None):
    t0 = time.time()
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
        b = r.read() if limit is None else r.read(limit)
        return r.status, b, round(time.time() - t0, 1)


def get_page(slug):
    u = f"https://dati.inail.it/portale/it/dataset/infortuni-sul-lavoro/dati-con-cadenza-mensile/{slug}.html"
    try:
        st, b, sec = fetch(u, 60)
        s = b.decode("utf-8", "ignore")
        open(os.path.join(PAGES, slug + ".html"), "w", encoding="utf-8").write(s)
        zips = sorted(set(re.findall(r'https?://[^"\s<>]+\.zip', s)))
        csvz = [z for z in zips if "_csv.zip" in z.lower()]
        m = re.search(r"Copertura temporale:\s*([0-9\-]+)", s)
        # stated size for CSV
        m2 = re.search(r"Formato ZIP\s*—\s*([\d,\.]+)\s*KB:\s*CSV", s)
        return {"slug": slug, "page_url": u, "status": st, "sec": sec, "bytes": len(b),
                "zip_url": csvz[0] if csvz else None, "coverage": m.group(1) if m else None,
                "csv_kb": m2.group(1) if m2 else None}
    except Exception as e:
        return {"slug": slug, "page_url": u, "error": repr(e)[:200]}


with ThreadPoolExecutor(max_workers=4) as ex:
    pages = list(ex.map(get_page, slugs))

print("pages fetched:", len(pages))
meta = {"generated": time.strftime("%Y-%m-%dT%H:%M:%S"), "pages": pages, "downloads": {}}
for p in pages:
    print(" ", p["slug"], p.get("zip_url"), p.get("csv_kb"), p.get("coverage"), p.get("error", ""))


def download(p):
    if not p.get("zip_url"):
        return p["slug"], {"error": "no zip url"}
    u = p["zip_url"]
    fn = u.split("/")[-1]
    fp = os.path.join(ZIPS, fn)
    if os.path.exists(fp) and os.path.getsize(fp) > 500:
        b = open(fp, "rb").read()
        return p["slug"], {"file": fn, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "cached": True}
    last = None
    for attempt in range(2):
        try:
            t0 = time.time()
            req = urllib.request.Request(u, headers=UA)
            with urllib.request.urlopen(req, timeout=240, context=ctx) as r:
                b = r.read()
                st = r.status
            open(fp, "wb").write(b)
            return p["slug"], {"file": fn, "url": u, "status": st, "bytes": len(b),
                               "sha256": hashlib.sha256(b).hexdigest(), "sec": round(time.time() - t0, 1)}
        except Exception as e:
            last = repr(e)[:200]
            time.sleep(2)
    return p["slug"], {"error": last, "url": u}


t0 = time.time()
with ThreadPoolExecutor(max_workers=3) as ex:
    results = list(ex.map(download, [p for p in pages if p.get("zip_url")]))
for slug, info in results:
    meta["downloads"][slug] = info
    print("DL", slug, info.get("bytes", info.get("error")), info.get("sha256", "")[:12], info.get("sec", ""))
meta["total_sec"] = round(time.time() - t0, 1)
json.dump(meta, open(os.path.join(BASE, "stage2_it_zip_fetch_meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("done in", meta["total_sec"], "s; total MB", round(sum(v.get("bytes", 0) for v in meta["downloads"].values()) / 1e6, 1))
