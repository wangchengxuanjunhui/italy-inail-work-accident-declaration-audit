# -*- coding: utf-8 -*-
import sys
import time

sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3")
from eh_sys import Sess

ROWS = [
    ("Campo", "Giuseppe", "g.campo@inail.it",
     "Department of Medicine, Epidemiology, Occupational and Environmental Hygiene, INAIL, Rome, Italy"),
    ("Fedeli", "Ugo", "ugo.fedeli@azero.veneto.it",
     "Azienda Zero, Epidemiological Service, Veneto Region, Padua, Italy"),
    ("de' Donato", "Francesca K.", "f.dedonato@deplazio.it",
     "Department of Epidemiology, Lazio Regional Health Service, ASL ROMA 1, Rome, Italy"),
]

s = Sess()
p = s.page()
p.bring_to_front()
dialogs = []
p.on("dialog", lambda d: (dialogs.append(d.message), d.accept()))
print("URL", p.url)


def box(sel):
    loc = p.locator(sel).first
    loc.scroll_into_view_if_needed()
    return loc.bounding_box()


def fill(sel, text):
    b = box(sel)
    p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
    time.sleep(0.12)
    p.keyboard.press("Control+A")
    p.keyboard.type(text, delay=2)
    time.sleep(0.12)


for i, (sur, given, email, aff) in enumerate(ROWS, 1):
    fill(f'input[name="re_first_name{i}"]', sur)
    fill(f'input[name="re_family_name{i}"]', given)
    fill(f'input[name="re_email{i}"]', email)
    fill(f'input[name="re_institution{i}"]', aff)

print("values", p.evaluate("""() => {
  const o = {};
  for (let i = 1; i <= 3; i++) {
    o['r' + i] = [document.signform['re_first_name' + i].value, document.signform['re_family_name' + i].value,
                  document.signform['re_email' + i].value, document.signform['re_institution' + i].value];
  }
  return o;
}"""))
print("dialogs", dialogs)
s.shot(p, "r20_step6_filled.png")
b = box('input[name="nextstep"]')
p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
time.sleep(5)
print("URL after", p.url)
print("TEXT", s.text(p)[:3500])
print("dialogs after", dialogs)
s.shot(p, "r21_step7.png")
s.close()
