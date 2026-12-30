# -*- coding: utf-8 -*-
"""Fetch candidate journal pages for stage-3 selection."""
import re, ssl, urllib.request, sys, os, time, hashlib

CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}
HERE = os.path.dirname(os.path.abspath(__file__))
EVID = os.path.join(HERE, "journal_pages")
os.makedirs(EVID, exist_ok=True)

def get(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
            raw = r.read()
            enc = r.headers.get_content_charset() or "utf-8"
            return {"status": r.status, "bytes": len(raw), "elapsed": round(time.time()-t0, 2),
                    "final_url": r.geturl(), "raw": raw, "text": raw.decode(enc, errors="replace")}
    except Exception as e:
        return {"status": None, "error": repr(e)[:200], "elapsed": round(time.time()-t0, 2)}

def clean(html):
    cnt = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    cnt = re.sub(r"<style.*?</style>", " ", cnt, flags=re.S | re.I)
    cnt = re.sub(r"<[^>]+>", " ", cnt)
    cnt = cnt.replace("&nbsp;", " ").replace("&amp;", "&").replace("&#39;", "'").replace("&quot;", '"')
    return re.sub(r"\s+", " ", cnt).strip()

def links(html):
    out = []
    for m in re.finditer(r'href=["\']([^"\']+)["\']', html, re.I):
        h = m.group(1).strip()
        if h.startswith("#") or h.startswith("javascript") or h.startswith("mailto"): continue
        if h not in out: out.append(h)
    return out

if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "https://e-epih.org/"
    name = sys.argv[2] if len(sys.argv) > 2 else "page"
    r = get(url)
    print("URL", url, "status", r.get("status"), "bytes", r.get("bytes"), "elapsed", r.get("elapsed"), "final", r.get("final_url"), "err", r.get("error"))
    if r.get("text"):
        html = r["text"]
        of = os.path.join(EVID, name + ".html")
        open(of, "w", encoding="utf-8").write(html)
        print("SAVED", of, os.path.getsize(of), hashlib.sha256(r["raw"]).hexdigest()[:16])
        m = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
        print("TITLE:", (m.group(1).strip() if m else ""))
        txt = clean(html)
        tf = os.path.join(EVID, name + ".txt")
        open(tf, "w", encoding="utf-8").write(txt)
        print("TEXT LEN", len(txt))
        print("TEXT[:2500]:", txt[:2500])
        ls = links(html)
        print("LINKS:", len(ls))
        for l in ls[:120]:
            print("  ", l)
