# Laboratorio 3D — propuestas para davidantizar.com

Cinco portadas con **three.js** y la misma baraja: siete cartas de colección, siete puertas reales.

| # | Propuesta | Gesto |
|---|---|---|
| 01 | [El mazo](01-mazo/) | arrastrar para girar el abanico |
| 02 | [El sobre](02-booster/) | **rasgar el sobre con el dedo** ← la elegida |
| 03 | [La galería](03-galeria/) | recorrer el pasillo con scroll |
| 04 | [La constelación](04-constelacion/) | orbitar alrededor del núcleo |
| 05 | [La mesa](05-mesa/) | repartir las cartas sobre fieltro |

Sin build, sin frameworks, sin backend: `three@0.160.0` y JavaScript plano.
Las cartas se generan en canvas (`shared/carta.js`) con el arte de `assets/cartas`.

**La 02 está publicada en producción**: es la portada de [davidantizar.com](https://davidantizar.com),
con la versión anterior sin 3D en `https://davidantizar.com/clasico.html`. Este repositorio queda como
taller de las otras cuatro y como banco de pruebas antes de tocar el sitio real.

## Ver

```bash
python3 -m http.server 8931 --bind 127.0.0.1     # desde la raíz
# http://127.0.0.1:8931/02-booster/
```

## Verificar el gesto (headless)

`scripts/rasgar.py` arrastra de verdad por el sobre (ratón o dedo) y deja tres capturas: cerrado,
a medio rasgar y abierto; en móvil, además, la carta ampliada.

```bash
uv run --with websocket-client python scripts/rasgar.py http://127.0.0.1:8931/02-booster/ shots/e02 escritorio
uv run --with websocket-client python scripts/rasgar.py http://127.0.0.1:8931/02-booster/ shots/m02 movil
```

Contrato de la escena: `window.__listo`, `window.__estado()` y `window.__dbg`.

## Datos y cartas

`shared/datos.js` es la única verdad (`id`, `nombre`, `rasgo`, `pv`, `url`, `rareza`, `material`,
`etiqueta`, `flavor`). `shared/carta.js` pinta la textura 1024×1432. No se inventan cifras: son las
siete puertas vivas de la web.
