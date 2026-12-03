#!/usr/bin/env python3
"""Prueba el gesto de rasgado y las capturas de la propuesta 02.

uso: rasgar.py <url> <prefijo> [escritorio|movil] [--servir RUTA]
Genera <prefijo>-cerrado.png, -rasgando.png, -abierto.png y, en móvil, -ampliada.png
Con --servir levanta su propio servidor estatico: el servidor de fondo se muere y
las capturas salen en blanco sin dar ni un error.
"""
import sys, os, time, json, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
sys.path.insert(0, os.path.dirname(__file__))
from probe import CDP


def raton(c, tipo, x, y, botones=1):
    c.cmds("Input.dispatchMouseEvent", type=tipo, x=x, y=y, button="left",
           buttons=botones, clickCount=1, pointerType="mouse")


def dedo(c, tipo, x, y):
    pts = [{"x": x, "y": y, "id": 1, "radiusX": 6, "radiusY": 6, "force": 1}] if tipo != "touchEnd" else []
    c.cmds("Input.dispatchTouchEvent", type=tipo, touchPoints=pts)


def main():
    args = sys.argv[1:]
    servir = None
    if "--servir" in args:
        k = args.index("--servir"); servir = args[k + 1]; del args[k:k + 2]
    url, pref = args[0], args[1]
    modo = args[2] if len(args) > 2 else "escritorio"
    srv = None
    if servir:
        puerto = int(url.split("//")[1].split("/")[0].split(":")[1])
        h_srv = functools.partial(SimpleHTTPRequestHandler, directory=os.path.abspath(servir))
        srv = ThreadingHTTPServer(("127.0.0.1", puerto), h_srv); srv.daemon_threads = True
        threading.Thread(target=srv.serve_forever, daemon=True).start(); time.sleep(.6)
    movil = modo == "movil"
    w, h = (390, 844) if movil else (1440, 900)
    # mobile=True rompe la captura del canvas WebGL en SwiftShader: se simula con viewport estrecho
    c = CDP(url, w, h, mobile=False, dsf=1)
    try:
        if movil:
            c.cmds("Emulation.setTouchEmulationEnabled", enabled=True, maxTouchPoints=5)
        c.navegar()
        ok = c.esperar("window.__listo === true", 60)
        time.sleep(3.0)
        c.capturar(f"{pref}-cerrado.png")
        print("cerrado:", json.dumps(c.js("JSON.stringify(window.__estado())"), ensure_ascii=False))

        # el gesto: arrastrar de izquierda a derecha por la mitad del sobre
        y = int(h * 0.46)
        x0, x1 = int(w * 0.16), int(w * 0.80)
        pasos = 16
        if movil:
            dedo(c, "touchStart", x0, y)
        else:
            raton(c, "mousePressed", x0, y)
        for i in range(1, pasos + 1):
            x = x0 + (x1 - x0) * i // pasos
            if movil:
                dedo(c, "touchMove", x, y)
            else:
                raton(c, "mouseMoved", x, y)
            time.sleep(0.035)
            if i == int(pasos * 0.6):
                c.capturar(f"{pref}-rasgando.png")
                st = c.js("JSON.stringify(window.__estado())")
                print("rasgando:", st)
        if movil:
            dedo(c, "touchEnd", x1, y)
        else:
            raton(c, "mouseReleased", x1, y, botones=0)

        time.sleep(4.5)
        c.capturar(f"{pref}-abierto.png")
        print("abierto:", json.dumps(c.js("JSON.stringify(window.__estado())"), ensure_ascii=False))

        if movil:
            # tocar la carta central de la fila de abajo para ampliarla
            tx, ty = int(w * 0.40), int(h * 0.43)
            dedo(c, "touchStart", tx, ty)
            dedo(c, "touchEnd", tx, ty)
            time.sleep(1.8)
            c.capturar(f"{pref}-ampliada.png")
            print("ampliada:", json.dumps(c.js("JSON.stringify(window.__estado())"), ensure_ascii=False))

        print("errores:", json.dumps(c.errores[:5], ensure_ascii=False))
    finally:
        c.cerrar()
        if srv: srv.shutdown()


if __name__ == "__main__":
    main()
