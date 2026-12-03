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
con la versión anterior sin 3D en `https://davidantizar.com/clasico.html`. Este repositorio es el
taller: aquí se prueba y desde aquí se sube.

## Cómo se ve la 02

- **Primer estado: solo el sobre.** Sin titulares, sin botones, sin pistas de texto. Fondo negro con
  polvo en suspensión y un resplandor tenue detrás. El sobre respira y sigue al puntero.
- **Foil de estudio, no un plano dorado.** El material es metal (metalness .78) y el brillo lo pone un
  `envMap` generado en canvas con cajas de luz reales (`CARTA.estudio`). El color sale de una base
  champagne uniforme, con grano fino, mapa de rugosidad y relieve. **Sin softbox frontal el metal se ve
  mate**: en equirect, el frontal son los dos bordes de la imagen, no el centro.
- **Se rompe en cualquier dirección**: el primer tramo del arrastre decide el corte y el sobre se parte por
  ese plano, sea horizontal, vertical o diagonal. Las dos mitades son recortes reales de la misma caja
  (`clippingPlanes`), así que el corte se ve limpio en cualquier ángulo.
- **La apertura es una puerta sobre el corte**: la mitad arrancada gira sobre el eje del corte (tres grupos
  encadenados: orientar → girar → deshacer la orientación) y se va hacia atrás mientras la otra se hunde.
  Las siete cartas salen después, en abanico (escritorio) o en rejilla 4+3 (móvil).

## Ver

```bash
python3 -m http.server 8931 --bind 127.0.0.1     # desde la raíz
# http://127.0.0.1:8931/02-booster/
```

## Verificar sin navegador a la vista

Los tres scripts levantan **su propio servidor** con `--servir`: el `http.server` de fondo se muere sin
avisar y la captura sale en blanco sin dar ni un error.

```bash
# una captura suelta
uv run --with websocket-client python scripts/ver.py "http://127.0.0.1:8931/02-booster/" shots/x.png --servir .

# el gesto completo: cerrado, rasgando, abierto y (en móvil) la carta ampliada
uv run --with websocket-client python scripts/rasgar.py "http://127.0.0.1:8931/02-booster/" shots/e02 escritorio --servir .
uv run --with websocket-client python scripts/rasgar.py "http://127.0.0.1:8931/02-booster/" shots/m02 movil --servir .
```

Contrato de la escena: `window.__listo`, `window.__estado()` y `window.__dbg`.

## Subir a producción

El HTML de producción **no se edita a mano**: se genera desde la 02.

```bash
cp shared/carta.js ../DavidAntizar.com/assets/js/carta.js
python3 scripts/a_produccion.py          # rutas, cabeza SEO, three.js local y red de seguridad
```

`scripts/cabeza-produccion.html` guarda el `<head>` del sitio real (title, og, twitter, canonical,
manifest, iconos, preloads). Si cambia el SEO, se cambia ahí.

## Datos y cartas

`shared/datos.js` es la única verdad (`id`, `nombre`, `rasgo`, `pv`, `url`, `rareza`, `material`,
`etiqueta`, `flavor`). `shared/carta.js` pinta la textura 1024×1432. No se inventan cifras: son las
siete puertas vivas de la web.
