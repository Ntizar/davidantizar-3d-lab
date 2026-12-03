#!/usr/bin/env python3
"""Rasga el sobre en la dirección que le pidas y captura el resultado.

uso: corte.py <url> <prefijo> [h|v|d] [--servir RUTA]

h  horizontal (izquierda a derecha)
v  vertical (arriba abajo)
d  diagonal (arriba izquierda a abajo derecha)
"""
import sys, os, time, json, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
sys.path.insert(0, os.path.dirname(__file__))
from probe import CDP

TRAZOS = {
    "h": ((0.38, 0.42), (0.62, 0.42)),
    "v": ((0.50, 0.27), (0.50, 0.73)),
    "d": ((0.41, 0.30), (0.59, 0.70)),
    "i": ((0.62, 0.42), (0.38, 0.42)),
}


def raton(c, tipo, x, y, botones=1):
    c.cmds("Input.dispatchMouseEvent", type=tipo, x=x, y=y, button="left",
           buttons=botones, clickCount=1, pointerType="mouse")


def main():
    args = sys.argv[1:]
    servir = None
    movil = "--movil" in args
    if movil: args.remove("--movil")
    if "--servir" in args:
        k = args.index("--servir"); servir = args[k + 1]; del args[k:k + 2]
    url, pref = args[0], args[1]
    modo = args[2] if len(args) > 2 else "h"
    srv = None
    if servir:
        puerto = int(url.split("//")[1].split("/")[0].split(":")[1])
        h_srv = functools.partial(SimpleHTTPRequestHandler, directory=os.path.abspath(servir))
        srv = ThreadingHTTPServer(("127.0.0.1", puerto), h_srv); srv.daemon_threads = True
        threading.Thread(target=srv.serve_forever, daemon=True).start(); time.sleep(.6)
    w, h = (390, 844) if movil else (1440, 900)
    c = CDP(url, w, h, mobile=False, dsf=2 if movil else 1)
    try:
        if movil: c.cmds("Emulation.setTouchEmulationEnabled", enabled=True, maxTouchPoints=5)
        c.navegar()
        c.esperar("window.__listo === true", 60)
        time.sleep(2.5)
        c.capturar(f"{pref}-cerrado.png")

        (ax, ay), (bx, by) = TRAZOS[modo]
        x0, y0 = int(w * ax), int(h * ay)
        x1, y1 = int(w * bx), int(h * by)
        pasos = 18
        raton(c, "mousePressed", x0, y0)
        for i in range(1, pasos + 1):
            raton(c, "mouseMoved", x0 + (x1 - x0) * i // pasos, y0 + (y1 - y0) * i // pasos)
            time.sleep(0.03)
            if i == int(pasos * 0.55):
                c.capturar(f"{pref}-cortando.png")
                print("cortando:", c.js("JSON.stringify(window.__estado())"))
        raton(c, "mouseReleased", x1, y1, botones=0)
        time.sleep(1.0)
        c.capturar(f"{pref}-abriendo.png")
        time.sleep(4.5)
        c.capturar(f"{pref}-abierto.png")
        print("abierto:", c.js("JSON.stringify(window.__estado())"))
        print("errores:", json.dumps(c.errores[:5], ensure_ascii=False))
    finally:
        c.cerrar()
        if srv: srv.shutdown()


if __name__ == "__main__":
    main()
