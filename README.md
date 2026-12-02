# Laboratorio 3D — propuestas para davidantizar.com

Cinco portadas con **three.js** y la misma baraja: siete cartas de colección, siete puertas reales.

| # | Propuesta | Gesto |
|---|---|---|
| 01 | [El mazo](01-mazo/) | arrastrar para girar el abanico |
| 02 | [El sobre](02-booster/) | abrir el booster |
| 03 | [La galería](03-galeria/) | recorrer el pasillo con scroll |
| 04 | [La constelación](04-constelacion/) | orbitar alrededor del núcleo |
| 05 | [La mesa](05-mesa/) | repartir las cartas sobre fieltro |

Sin build, sin frameworks, sin backend: `three@0.160.0` desde CDN y JavaScript plano.
Las cartas se generan en canvas (`shared/carta.js`) con el arte de `assets/cartas`.

Los siete enlaces reales están también en un `<nav>` oculto para lectores de pantalla y sin JS.
