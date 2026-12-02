#!/usr/bin/env python3
"""Captura las cinco propuestas en escritorio y móvil."""
import sys, os, time, json
sys.path.insert(0, os.path.dirname(__file__))
from probe import CDP

BASE = "http://127.0.0.1:8931"
JOBS = [
    ("01-mazo", "e-01", None, 2.5),
    ("02-booster", "e-02", "document.getElementById('cta').click()", 5.5),
    ("03-galeria", "e-03", "window.scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*0.36)", 3.5),
    ("04-constelacion", "e-04", None, 4.0),
    ("05-mesa", "e-05", None, 5.0),
]
MOVIL = [("01-mazo", None), ("02-booster", "document.getElementById('cta').click()"),
         ("03-galeria", "window.scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*0.40)"),
         ("04-constelacion", None), ("05-mesa", None)]

def una(url, out, accion, espera, w, h, movil, dsf):
    c = CDP(url, w, h, mobile=movil, dsf=dsf)
    try:
        c.navegar()
        ok = c.esperar("window.__listo === true", 60)
        time.sleep(2.2)
        if accion:
            c.js(accion); time.sleep(espera)
        else:
            time.sleep(espera)
        c.capturar(out)
        est = c.js("window.__estado?JSON.stringify(window.__estado()):null")
        return {"ok": ok, "out": out, "estado": est, "err": c.errores[:3]}
    finally:
        c.cerrar()

res = []
for slug, nombre, accion, espera in JOBS:
    r = una(f"{BASE}/{slug}/", f"shots/{nombre}.png", accion, espera, 1600, 1000, False, 1)
    print(json.dumps(r, ensure_ascii=False)); res.append(r)
for slug, accion in MOVIL:
    r = una(f"{BASE}/{slug}/", f"shots/m-{slug[:2]}.png", accion, 5.0, 390, 844, True, 2)
    print(json.dumps(r, ensure_ascii=False)); res.append(r)
