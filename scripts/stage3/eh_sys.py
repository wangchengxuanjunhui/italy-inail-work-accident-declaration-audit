# -*- coding: utf-8 -*-
"""Epidemiology and Health submission system (submit.e-epih.org) helpers:
CDP at 9222, real mouse clicks, dump fields."""
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright

PORT = 9222
OUT = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3\eh_sub"


class Sess:
    def __init__(self):
        self.pw = sync_playwright().start()
        self.br = self.pw.chromium.connect_over_cdp(f"http://127.0.0.1:{PORT}")
        self.ctx = self.br.contexts[0]

    def page(self):
        pages = [p for p in self.ctx.pages if "submit.e-epih.org" in p.url.lower()]
        if not pages:
            pages = [p for p in self.ctx.pages if "e-epih.org" in p.url.lower()]
        if not pages:
            raise RuntimeError("no page; have " + " | ".join(p.url for p in self.ctx.pages))
        return pages[-1]

    def click(self, p, x, y, wait=0.8):
        p.mouse.click(x, y)
        time.sleep(wait)

    def click_text(self, p, text, exact=True, wait=1.5):
        r = p.evaluate("""([text, exact]) => {
            const els = [...document.querySelectorAll('a,button,input[type=submit],input[type=button],input[type=image],label,div,span')];
            const vis = els.map(e => ({e, r: e.getBoundingClientRect(), t: (e.innerText||e.value||'').trim()}))
              .filter(o => o.r.width > 0 && o.r.height > 0 && (exact ? o.t === text : o.t.includes(text)));
            vis.sort((a,b) => a.t.length - b.t.length);
            if (!vis.length) return null;
            const r = vis[0].r;
            return {x: r.x + r.width/2, y: r.y + r.height/2, t: vis[0].t.slice(0,80), tag: vis[0].e.tagName};
        }""", [text, exact])
        if not r:
            raise RuntimeError("text not found: " + text)
        p.mouse.click(r["x"], r["y"])
        time.sleep(wait)
        return r

    def click_sel(self, p, sel, nth=0, wait=1.2):
        loc = p.locator(sel).nth(nth)
        loc.scroll_into_view_if_needed()
        b = loc.bounding_box()
        if not b:
            raise RuntimeError("no bbox " + sel)
        p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
        time.sleep(wait)

    def shot(self, p, name):
        import os
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, name)
        p.screenshot(path=path, full_page=False)
        print("SHOT", path)
        return path

    def text(self, p, n=6000):
        return p.inner_text("body")[:n]

    def close(self):
        try:
            self.pw.stop()
        except Exception:
            pass


def dump(p, label=""):
    print("=== " + label + " ===")
    print("URL", p.url)
    print("TITLE", p.title())
    for f in p.evaluate("""() => [...document.querySelectorAll('input,select,textarea,button,a')].map(e => {
        const r = e.getBoundingClientRect();
        const vis = r.width > 0 && r.height > 0;
        return {tag:e.tagName, type:e.type||'', name:e.name||'', id:e.id||'', txt:(e.innerText||e.value||'').trim().slice(0,70),
                x:Math.round(r.x), y:Math.round(r.y), x2:Math.round(r.x+r.width), y2:Math.round(r.y+r.height), vis,
                checked: e.type==='checkbox'||e.type==='radio' ? e.checked : undefined, val: e.tagName==='SELECT' ? e.value : undefined};
    }).filter(o => o.vis)"""):
        print(f)
