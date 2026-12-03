"""Captura una pagina con su propio servidor: asi no queda ninguno huerfano ni se muere a mitad.

    python scripts/ver.py URL salida.png [--w 1100] [--h 760] [--espera 4] [--js "..."]

Si se pasa --servir RUTA se levanta un servidor estatico en el puerto de la URL.
"""
import argparse, os, sys, threading, time, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from probe import CDP


def servir(ruta, puerto):
    h = functools.partial(SimpleHTTPRequestHandler, directory=os.path.abspath(ruta))
    s = ThreadingHTTPServer(("127.0.0.1", puerto), h)
    s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url"); ap.add_argument("salida")
    ap.add_argument("--servir", default=None)
    ap.add_argument("--w", type=int, default=1100); ap.add_argument("--h", type=int, default=760)
    ap.add_argument("--espera", type=float, default=4)
    ap.add_argument("--js", default=None)
    ap.add_argument("--movil", action="store_true")
    a = ap.parse_args()

    srv = None
    if a.servir:
        puerto = int(a.url.split("//")[1].split("/")[0].split(":")[1])
        srv = servir(a.servir, puerto)
        time.sleep(0.6)

    c = CDP(a.url, a.w, a.h, mobile=a.movil)
    try:
        c.navegar()
        try:
            c.esperar("window.__listo===true", 90)
        except Exception:
            print("aviso: __listo no llego (la escena no arranco)")
        time.sleep(a.espera)
        if a.js:
            print("js:", c.js(a.js))
        c.capturar(a.salida)
        print("estado:", c.js("window.__estado ? window.__estado() : null"))
        print("errores:", c.errores[:4])
        print("png:", a.salida)
    finally:
        c.cerrar()
        if srv:
            srv.shutdown()


if __name__ == "__main__":
    main()
