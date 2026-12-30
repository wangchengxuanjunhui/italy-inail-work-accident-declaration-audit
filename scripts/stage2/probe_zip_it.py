# -*- coding: utf-8 -*-
import os, io, zipfile, urllib.request, ssl, time, hashlib, csv, collections

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "_probe")
os.makedirs(OUT, exist_ok=True)
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/158.0"}
u = "https://dati.inail.it/opendata/downloads/daticoncadenzamensileinfortuni/zip/DatiConCadenzaMensileInfortuniEmiliaRomagna_csv.zip"
t0 = time.time()
req = urllib.request.Request(u, headers=UA)
with urllib.request.urlopen(req, timeout=180, context=ctx) as r:
    b = r.read()
    st = r.status
print("downloaded", st, len(b), round(time.time() - t0, 1), "sha", hashlib.sha256(b).hexdigest()[:12])
open(os.path.join(OUT, "DatiConCadenzaMensileInfortuniEmiliaRomagna_csv.zip"), "wb").write(b)
z = zipfile.ZipFile(io.BytesIO(b))
print("zip members", len(z.namelist()))
for n in z.namelist()[:20]:
    print("  ", n, z.getinfo(n).file_size)
# find csv
names = [n for n in z.namelist() if n.lower().endswith(".csv")]
if names:
    raw = z.read(names[0])
    print("csv bytes", len(raw), "first line", raw[:300])
    txt = raw.decode("utf-8", "ignore")
    lines = txt.splitlines()
    print("lines", len(lines))
    print("head:")
    for l in lines[:6]:
        print("  ", l[:400])
    # parse header
    rd = list(csv.reader(lines[:5]))
    print("header fields", len(rd[0]) if rd else 0)
    # detect delimiter
    delim = ";" if ";" in lines[0] else ","
    rdr = csv.DictReader(io.StringIO(txt), delimiter=delim)
    rows = list(rdr)
    print("rows", len(rows), "fields", rdr.fieldnames[:30] if rdr.fieldnames else None)
    if rows:
        for k in ["DataRilevazione", "DataAccadimento", "DataProtocollo", "Regione", "MeseAccadimento", "AnnoAccadimento"]:
            if k in rows[0]:
                c = collections.Counter(x.get(k, "") for x in rows)
                print(" ", k, len(c), c.most_common(4))
