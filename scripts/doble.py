#!/usr/bin/env python3
"""Navega, espera __listo, clica, espera y captura dos veces."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(__file__))
from probe import CDP

url, out1, out2 = sys.argv[1], sys.argv[2], sys.argv[3]
sel = sys.argv[4] if len(sys.argv) > 4 else "document.getElementById('cta').click()"
espera = float(sys.argv[5]) if len(sys.argv) > 5 else 3.2
w = int(sys.argv[6]) if len(sys.argv) > 6 else 1440
h = int(sys.argv[7]) if len(sys.argv) > 7 else 900
movil = len(sys.argv) > 8 and sys.argv[8] == "movil"

c = CDP(url, w, h, mobile=movil, dsf=2 if movil else 1)
try:
    c.navegar()
    ok = c.esperar("window.__listo === true", 50)
    time.sleep(2.0)
    c.capturar(out1)
    if sel and sel != "-":
        c.js(sel)
        time.sleep(espera)
    c.capturar(out2)
    print(json.dumps({"listo": ok, "estado": c.js("window.__estado?window.__estado():null"),
                      "errores": c.errores[:8], "a": out1, "b": out2}, ensure_ascii=False, indent=1))
finally:
    c.cerrar()
