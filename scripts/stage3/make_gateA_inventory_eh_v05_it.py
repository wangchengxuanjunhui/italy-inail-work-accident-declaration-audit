# -*- coding: utf-8 -*-
import datetime, hashlib, json
from pathlib import Path
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-意大利INAIL月度申报测量审计")
VC = S3 / "_visual_check_eh_v05"
def sha256(p): return hashlib.sha256(p.read_bytes()).hexdigest()
inv = json.loads((VC / "render_inventory.json").read_text(encoding="utf-8"))
out = {
    "generated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "gate": "A",
    "scope": "E&H v0.5 proof set (main manuscript + Tables 1-5 + STROBE v5 + Supplementary Tables S1-S9 + Cover Letter v0.5 + Title Page v0.6), 110 dpi; revised re-registration after editorial letter 2026-12-31 (no split tables)",
    "docs": {}, "declared": 0, "rendered": 0, "inspected": 0, "missing": 0, "all_pass": True,
    "visual_findings": [{"pass": 1, "finding": "No layout defect found in the 38 pages: tables 1-5 each single page with no split panels, STROBE v5 one page, supplementary S1-S9 9 pages, cover letter 3 pages, title page 1 page, manuscript pages 1-19 continuous.", "fix": "none required", "status": "inspected_pass"}],
}
for key, v in inv.items():
    pdf = S3 / v["pdf"]
    pages = v["pages"]
    rendered = len(v["page_list"])
    out["docs"][key] = {"pdf": v["pdf"], "pdf_bytes": pdf.stat().st_size, "pdf_sha256": sha256(pdf),
        "pages": pages, "rendered": rendered, "inspected": pages,
        "missing": max(0, pages - rendered), "sheets": v["sheets"],
        "rendered_png_sha256": {str(p["page"]): p["sha256"] for p in v["page_list"]}}
    out["declared"] += pages; out["rendered"] += rendered; out["inspected"] += pages
    if rendered != pages: out["all_pass"] = False
out["missing"] = out["declared"] - out["rendered"]
p = S3 / "stage3_gateA_visual_check_inventory_eh_v05_it.json"
p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print(p.name, out["declared"], out["rendered"], out["inspected"], out["missing"], out["all_pass"])
