# -*- coding: utf-8 -*-
"""Inspect cached INAIL pages for historical / semi-annual data links."""
import os, re

BASE = os.path.dirname(os.path.abspath(__file__))
R29 = os.path.join(BASE, "..", "..", "round029_radar", "_cache_r29")

for fn in ["it_inail_storici.html", "it_inail_semestrale.html", "it_inail_tabelle_mensile.html", "it_inail_infortuni_page.html", "it_inail_openapi.html"]:
    t = open(os.path.join(R29, fn), encoding="utf-8", errors="ignore").read()
    print("=" * 20, fn, len(t))
    links = re.findall(r'href=["\']([^"\']+)["\']', t)
    seen = set()
    for l in links:
        ll = l.lower()
        if any(k in ll for k in ["pdf", "xls", "csv", "zip", "stor", "semestr", "annu", "mensil", "json", "api", "dati", "open"]):
            if l not in seen:
                seen.add(l)
                print("  ", l[:200])
