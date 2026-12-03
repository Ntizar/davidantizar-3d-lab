"""Lleva la propuesta 02 del laboratorio al repo real: rutas, cabeza SEO y red de seguridad.

    python scripts/a_produccion.py [ruta-del-repo]

Hace el HTML de produccion a partir de 02-booster/index.html, sin editar nada a mano:
  - cabeza SEO (title, og, twitter, canonical, manifest, iconos, preloads) desde
    scripts/cabeza-produccion.html
  - rutas de assets del laboratorio (../assets, ../shared) a la raiz del dominio
  - three.js servido desde el propio dominio, no desde CDN
  - CARTA_BASE y CLASSIC_FALLBACK antes de cargar los datos
  - enlace discreto a la version sin 3D
El CSS y el JS de la escena NO se tocan aqui: viven en 02-booster/index.html.
"""
import os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(AQUI)
DESTINO = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Projects/DavidAntizar.com")

src = open(os.path.join(LAB, "02-booster", "index.html"), encoding="utf-8").read()
cabeza = open(os.path.join(AQUI, "cabeza-produccion.html"), encoding="utf-8").read()

# 1. cabeza del sitio en lugar de la del laboratorio
i = src.index('<link rel="icon"'); j = src.index('<style>')
s = src[:i] + cabeza + src[j:]

# 2. rutas a la raiz del dominio
s = s.replace("../assets/", "assets/")
s = s.replace("../shared/datos.js", "assets/js/datos.js")
s = s.replace("../shared/carta.js", "assets/js/carta.js")
s = s.replace("https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js", "assets/js/three.min.js")

# 3. base de assets y red de seguridad hacia clasico.html
s = s.replace('<script src="assets/js/datos.js"></script>',
              '<script>window.CARTA_BASE = "assets/"; window.CLASSIC_FALLBACK = "clasico.html";</script>\n'
              '<script src="assets/js/datos.js"></script>')

# 4. salida discreta a la version sin 3D: el enlace existe en el laboratorio pero oculto
s = s.replace('id="sin3d" href="clasico.html" hidden',
              'id="sin3d" href="clasico.html" title="Versión sin 3D, con el mazo en HTML"')

open(os.path.join(DESTINO, "index.html"), "w", encoding="utf-8").write(s)
print("escrito", os.path.join(DESTINO, "index.html"), len(s), "chars")
for marca in ("assets/js/three.min.js", "CARTA_BASE", "CLASSIC_FALLBACK", 'class="sin3d"'):
    print(("  ok  " if marca in s else "  FALTA ") + marca)
