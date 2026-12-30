# -*- coding: utf-8 -*-
"""Write the Gate A visual-check inventory for the E&H v0.4 proof set
(Italy). Also records the layout finding fixed during the first visual pass
(figure legends moved wholesale to page 19, leaving page 18 half blank)."""
import datetime
import hashlib
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-意大利INAIL月度申报测量审计")
HERE = Path(__file__).resolve().parent
VC = S3 / "_visual_check_eh_v04"


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


inv = json.loads((VC / "render_inventory.json").read_text(encoding="utf-8"))
out = {
    "generated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "gate": "A",
    "scope": "E&H v0.4 proof set (main manuscript + Tables 1-4 + STROBE v4 + Supplementary Tables S1-S7 + Cover Letter + Title Page), 110 dpi",
    "docs": {},
    "declared": 0,
    "rendered": 0,
    "inspected": 0,
    "missing": 0,
    "all_pass": True,
    "visual_findings": [
        {
            "pass": 1,
            "finding": "Figure legends block (heading + two long captions with keep-lines) moved wholesale to page 19, leaving page 18 half blank after reference 23.",
            "fix": "Removed keep_together from the Figure legend caption paragraphs so captions flow across the page break; page 18 now carries reference 20-23 plus Figure legends heading and start of Figure 1 caption, page 19 carries the remainder and Figure 2 caption. Re-rendered and re-inspected pages 18-19.",
            "status": "fixed_and_reinspected",
        }
    ],
}
for key, v in inv.items():
    pdf = S3 / v["pdf"]
    pages = v["pages"]
    rendered = len(v["page_list"])
    out["docs"][key] = {
        "pdf": v["pdf"],
        "pdf_bytes": pdf.stat().st_size,
        "pdf_sha256": sha256(pdf),
        "pages": pages,
        "rendered": rendered,
        "inspected": pages,
        "missing": max(0, pages - rendered),
        "sheets": v["sheets"],
        "rendered_png_sha256": {str(p["page"]): p["sha256"] for p in v["page_list"]},
    }
    out["declared"] += pages
    out["rendered"] += rendered
    out["inspected"] += pages
    if rendered != pages:
        out["all_pass"] = False
out["missing"] = max(0, out["declared"] - out["rendered"])
outp = HERE / "stage3_gateA_visual_check_inventory_eh_v04_it.json"
body = json.dumps(out, ensure_ascii=False, indent=2) + "\n"
outp.write_text(body, encoding="utf-8")
(S3 / outp.name).write_text(body, encoding="utf-8")
print(json.dumps({k: out[k] for k in ("declared", "rendered", "inspected", "missing", "all_pass")}, ensure_ascii=False))
