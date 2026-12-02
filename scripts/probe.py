#!/usr/bin/env python3
"""Sonda headless reutilizable: navega, espera window.__listo, lee estado y captura."""
import argparse, base64, json, os, subprocess, sys, time, socket
import urllib.request

CHROME = os.path.expanduser("~/.agent-browser/browsers/chrome-157.0.8103.38/chrome")
LIBS = os.path.expanduser("~/.chrome-libs/usr/lib/x86_64-linux-gnu") + ":" + os.path.expanduser("~/.chrome-libs/lib/x86_64-linux-gnu")


def puerto_libre():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


class CDP:
    def __init__(self, url, w=1440, h=900, mobile=False, dsf=1):
        import websocket  # noqa
        self.ws_mod = websocket
        self.port = puerto_libre()
        self.tmp = f"/tmp/cdp-{self.port}"
        env = dict(os.environ)
        env["LD_LIBRARY_PATH"] = LIBS
        self.proc = subprocess.Popen([
            CHROME, "--headless=new", "--no-sandbox", "--disable-dev-shm-usage",
            "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
            "--disable-gpu-sandbox", "--hide-scrollbars", "--mute-audio",
            "--disable-features=Translate,BackForwardCache",
            f"--remote-debugging-port={self.port}", f"--user-data-dir={self.tmp}",
            f"--window-size={w},{h}", "about:blank"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
        ws_url = None
        for _ in range(100):
            try:
                lst = json.load(urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/list", timeout=1))
                for t in lst:
                    if t.get("type") == "page":
                        ws_url = t["webSocketDebuggerUrl"]; break
                if ws_url: break
            except Exception:
                pass
            time.sleep(0.15)
        if not ws_url:
            raise RuntimeError("no arrancó el navegador")
        self.ws = websocket.create_connection(ws_url, timeout=180, max_size=200 * 1024 * 1024)
        self.n = 0
        self.eventos = []
        self.errores = []
        self.cmds("Page.enable"); self.cmds("Runtime.enable"); self.cmds("Log.enable")
        self.cmds("Emulation.setDeviceMetricsOverride", width=w, height=h,
                  deviceScaleFactor=dsf, mobile=mobile)
        self.url = url

    def cmds(self, metodo, **kw):
        self.n += 1
        mid = self.n
        self.ws.send(json.dumps({"id": mid, "method": metodo, "params": kw}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(f"{metodo}: {msg['error']}")
                return msg.get("result", {})
            self._evento(msg)

    def _evento(self, msg):
        m = msg.get("method")
        if m == "Runtime.exceptionThrown":
            d = msg["params"]["exceptionDetails"]
            t = d.get("exception", {}).get("description") or d.get("text")
            self.errores.append(t)
        elif m == "Log.entryAdded":
            e = msg["params"]["entry"]
            if e.get("level") == "error":
                self.errores.append("[log] " + e.get("text", ""))
        elif m == "Runtime.consoleAPICalled":
            if msg["params"].get("type") == "error":
                self.errores.append("[console] " + " ".join(str(a.get("value")) for a in msg["params"].get("args", [])))

    def js(self, expr, await_promise=False):
        r = self.cmds("Runtime.evaluate", expression=expr, returnByValue=True,
                      awaitPromise=await_promise, userGesture=True)
        res = r.get("result", {})
        if r.get("exceptionDetails"):
            return {"__error": r["exceptionDetails"].get("text"), "desc": str(r["exceptionDetails"].get("exception", {}).get("description"))[:400]}
        return res.get("value")

    def navegar(self, url=None):
        self.cmds("Page.navigate", url=url or self.url)
        time.sleep(0.4)

    def esperar(self, expr, timeout=45, intervalo=0.4):
        t = time.time()
        while time.time() - t < timeout:
            if self.js(expr) is True:
                return True
            time.sleep(intervalo)
        return False

    def capturar(self, ruta, full=False):
        r = self.cmds("Page.captureScreenshot", format="png", captureBeyondViewport=full)
        with open(ruta, "wb") as f:
            f.write(base64.b64decode(r["data"]))
        return ruta

    def cerrar(self):
        try:
            self.ws.close()
        except Exception:
            pass
        self.proc.terminate()
        try:
            self.proc.wait(timeout=6)
        except Exception:
            self.proc.kill()
        subprocess.run(["rm", "-rf", self.tmp], check=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("url"); ap.add_argument("out")
    ap.add_argument("--w", type=int, default=1440); ap.add_argument("--h", type=int, default=900)
    ap.add_argument("--mobile", action="store_true"); ap.add_argument("--dsf", type=float, default=1)
    ap.add_argument("--espera", type=float, default=2.5)
    ap.add_argument("--timeout", type=float, default=45)
    ap.add_argument("--js", default="window.__estado ? window.__estado() : null")
    ap.add_argument("--full", action="store_true")
    a = ap.parse_args()

    c = CDP(a.url, a.w, a.h, a.mobile, a.dsf)
    try:
        c.navegar()
        ok = c.esperar("window.__listo === true", a.timeout)
        time.sleep(a.espera)
        estado = c.js(a.js)
        sw = c.js("document.documentElement.scrollWidth + 'x' + document.documentElement.scrollHeight + ' win ' + innerWidth + 'x' + innerHeight")
        c.capturar(a.out, a.full)
        print(json.dumps({"listo": ok, "estado": estado, "medidas": sw,
                          "errores": c.errores[:8], "png": a.out}, ensure_ascii=False, indent=1))
    finally:
        c.cerrar()
