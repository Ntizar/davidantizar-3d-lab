/* =====================================================================
   da-3d-lab · generador de cartas de colección (textura 1024×1432)
   Marco dorado + ventana holo + nombre/PV + tipo + pie. Una sola verdad
   visual para las cinco propuestas.
   ===================================================================== */
(function () {
  const W = 1024, H = 1432;

  /* base de assets: "../assets/" en el laboratorio, "assets/" en davidantizar.com */
  const BASE = () => (window.CARTA_BASE || '../assets/');
  const FUENTES = (base) => [400, 500, 600, 700].map(p => ['Space Grotesk', base + 'fonts/space-grotesk-' + p + '.woff2', String(p)]);

  let listo = null;
  function preparar() {
    if (listo) return listo;
    const base = BASE();
    listo = Promise.all(FUENTES(base).map(async ([fam, url, peso]) => {
      try { const f = new FontFace(fam, `url(${url})`, { weight: peso }); await f.load(); document.fonts.add(f); }
      catch (e) { /* fuente de sistema como red */ }
    })).then(() => true);
    return listo;
  }

  const CACHE = {};
  function imagen(d) {
    if (CACHE[d.id]) return CACHE[d.id];
    CACHE[d.id] = new Promise((res) => {
      const img = new Image();
      img.onload = () => res(img);
      img.onerror = () => res(null);
      img.src = BASE() + 'cartas/' + d.material + '.webp';
    });
    return CACHE[d.id];
  }

  function rr(g, x, y, w, h, r) {
    g.beginPath();
    g.moveTo(x + r, y);
    g.arcTo(x + w, y, x + w, y + h, r);
    g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r);
    g.arcTo(x, y, x + w, y, r);
    g.closePath();
  }

  /* cubre un rectángulo con la imagen, recortada en el centro */
  function cubrir(g, img, x, y, w, h, zoom) {
    zoom = zoom || 1.06;
    const s = Math.max(w / img.width, h / img.height) * zoom;
    const dw = img.width * s, dh = img.height * s;
    g.drawImage(img, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh);
  }

  const NOMBRE_RAREZA = { comun: 'COMÚN', rara: 'RARA', holo: 'RARA HOLO', legendaria: '★ LEGENDARIA' };

  async function canvas(d, i, total) {
    const [img] = await Promise.all([imagen(d), preparar()]);
    const c = document.createElement('canvas');
    c.width = W; c.height = H;
    const g = c.getContext('2d');

    /* ---------- 1. marco metálico ---------- */
    const oro = g.createLinearGradient(0, 0, W, H);
    oro.addColorStop(0.00, '#fbe7a8');
    oro.addColorStop(0.20, '#e9c877');
    oro.addColorStop(0.42, '#a8812f');
    oro.addColorStop(0.62, '#f3d992');
    oro.addColorStop(0.82, '#b9963c');
    oro.addColorStop(1.00, '#f6e2a6');
    rr(g, 0, 0, W, H, 56); g.fillStyle = oro; g.fill();

    /* filo interior del marco */
    rr(g, 10, 10, W - 20, H - 20, 48);
    g.strokeStyle = 'rgba(255,255,255,.45)'; g.lineWidth = 2; g.stroke();

    /* ---------- 2. interior ---------- */
    const P = 30;
    rr(g, P, P, W - 2 * P, H - 2 * P, 34);
    const inte = g.createLinearGradient(0, P, 0, H - P);
    inte.addColorStop(0, '#262a33');
    inte.addColorStop(0.55, '#171a21');
    inte.addColorStop(1, '#0d0f14');
    g.fillStyle = inte; g.fill();
    g.strokeStyle = 'rgba(247,243,234,.26)'; g.lineWidth = 1.5; g.stroke();

    const M = P + 22;               // margen de contenido
    const AN = W - 2 * M;           // ancho útil

    /* ---------- 3. fila de nombre ---------- */
    const yNom = M + 8;
    /* símbolo de tipo en círculo dorado */
    g.save();
    g.beginPath(); g.arc(M + 32, yNom + 32, 32, 0, Math.PI * 2);
    const cg = g.createRadialGradient(M + 24, yNom + 22, 4, M + 32, yNom + 32, 34);
    cg.addColorStop(0, '#ffeeb8'); cg.addColorStop(1, '#b08a38');
    g.fillStyle = cg; g.fill();
    g.fillStyle = '#241a05';
    g.font = '700 34px "Space Grotesk", system-ui, sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(d.tipo, M + 32, yNom + 34);
    g.restore();

    /* nombre: se ajusta; si no cabe en una línea se reparte en dos sin tocar el PV */
    const ANCHO_NOMBRE = AN - 210;   // reserva real para el PV
    const NOM = d.nombre.toUpperCase();
    let lineas = [], cuerpo = 40;
    for (let c = 40; c >= 26; c -= 2) {
      g.font = `600 ${c}px "Space Grotesk", system-ui, sans-serif`;
      if (g.measureText(NOM).width <= ANCHO_NOMBRE) { cuerpo = c; lineas = [NOM]; break; }
    }
    if (!lineas.length) {
      cuerpo = 29;
      g.font = `600 ${cuerpo}px "Space Grotesk", system-ui, sans-serif`;
      let a = '', b = '';
      for (const p of NOM.split(' ')) {
        const prueba = a ? a + ' ' + p : p;
        if (g.measureText(prueba).width <= ANCHO_NOMBRE || !a) a = prueba;
        else b = b ? b + ' ' + p : p;
      }
      /* si la segunda línea se pasa, baja el cuerpo hasta que quepa */
      while (b && g.measureText(b).width > ANCHO_NOMBRE && cuerpo > 20) {
        cuerpo -= 1; g.font = `600 ${cuerpo}px "Space Grotesk", system-ui, sans-serif`;
      }
      lineas = [a, b].filter(Boolean);
    }
    g.fillStyle = '#F7F3EA';
    g.textAlign = 'left'; g.textBaseline = 'middle';
    g.letterSpacing = '2px';
    const yBase = lineas.length > 1 ? yNom + 12 : yNom + 34;
    const paso = lineas.length > 1 ? 32 : 0;
    lineas.forEach((ln, k) => g.fillText(ln, M + 80, yBase + k * paso));
    g.letterSpacing = '0px';

    /* PV a la derecha */
    g.textAlign = 'right';
    g.font = '500 26px "Space Grotesk", system-ui, sans-serif';
    g.fillStyle = 'rgba(247,243,234,.62)';
    const pvTxt = 'PV';
    g.fillText(pvTxt, W - M - 42, yNom + 36);
    g.font = '700 44px "Space Grotesk", system-ui, sans-serif';
    g.fillStyle = '#8FD6A1';
    g.fillText(String(d.pv), W - M, yNom + 34);

    /* hairline */
    g.strokeStyle = 'rgba(224,178,92,.45)'; g.lineWidth = 1.5;
    g.beginPath(); g.moveTo(M, yNom + 88); g.lineTo(W - M, yNom + 88); g.stroke();

    /* ---------- 4. ventana con arte ---------- */
    const VX = M, VY = yNom + 112, VW = AN, VH = 716;
    g.save();
    rr(g, VX, VY, VW, VH, 18); g.clip();

    /* base: foil arcoíris suave teñido del tono de la carta */
    const foil = g.createLinearGradient(VX, VY, VX + VW, VY + VH);
    foil.addColorStop(0, '#ff9ad5'); foil.addColorStop(0.2, '#ffd59a');
    foil.addColorStop(0.4, '#a8f0c6'); foil.addColorStop(0.6, '#9ad8ff');
    foil.addColorStop(0.8, '#c8a8ff'); foil.addColorStop(1, '#ff9ad5');
    g.globalAlpha = 0.55; g.fillStyle = foil; g.fillRect(VX, VY, VW, VH); g.globalAlpha = 1;

    /* arte real de la carta */
    if (img) {
      g.globalCompositeOperation = 'multiply';
      g.globalAlpha = 1;
      cubrir(g, img, VX, VY, VW, VH, 1.22);
      g.globalAlpha = 1;
      g.globalCompositeOperation = 'source-over';
      /* tiñe el arte con el tono de la carta sin perder la luz */
      g.globalCompositeOperation = 'color';
      g.globalAlpha = 0.42; g.fillStyle = d.tono; g.fillRect(VX, VY, VW, VH);
      g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    }

    /* lavado de color del tono (da familia cromática) */
    g.globalCompositeOperation = 'soft-light';
    g.fillStyle = d.tono; g.globalAlpha = 0.55;
    g.fillRect(VX, VY, VW, VH);
    g.globalAlpha = 1;

    /* anillos concéntricos grabados */
    g.globalCompositeOperation = 'overlay';
    for (let r = 40; r < VW * 0.95; r += 26) {
      g.beginPath(); g.arc(VX + VW / 2, VY + VH * 0.46, r, 0, Math.PI * 2);
      g.strokeStyle = 'rgba(255,255,255,.16)'; g.lineWidth = 1.2; g.stroke();
    }

    /* trama diagonal de foil */
    g.globalCompositeOperation = 'overlay';
    for (let x = -VH; x < VW + VH; x += 13) {
      g.beginPath(); g.moveTo(VX + x, VY); g.lineTo(VX + x + VH, VY + VH);
      g.strokeStyle = 'rgba(255,255,255,.13)'; g.lineWidth = 3; g.stroke();
    }

    /* foco de luz y viñeta */
    g.globalCompositeOperation = 'soft-light';
    const luz = g.createRadialGradient(VX + VW * 0.42, VY + VH * 0.32, 20, VX + VW * 0.42, VY + VH * 0.32, VW * 0.85);
    luz.addColorStop(0, 'rgba(255,248,220,.95)'); luz.addColorStop(0.5, 'rgba(255,236,180,.25)');
    luz.addColorStop(1, 'rgba(0,0,0,.75)');
    g.fillStyle = luz; g.fillRect(VX, VY, VW, VH);

    /* barrido especular */
    g.globalCompositeOperation = 'screen';
    const esp = g.createLinearGradient(VX, VY + VH, VX + VW, VY);
    esp.addColorStop(0.30, 'rgba(255,255,255,0)');
    esp.addColorStop(0.47, 'rgba(255,255,255,.22)');
    esp.addColorStop(0.53, 'rgba(255,255,255,.30)');
    esp.addColorStop(0.70, 'rgba(255,255,255,0)');
    g.fillStyle = esp; g.fillRect(VX, VY, VW, VH);
    g.restore();

    /* borde dorado de la ventana */
    rr(g, VX, VY, VW, VH, 18);
    g.strokeStyle = 'rgba(224,178,92,.92)'; g.lineWidth = 4; g.stroke();

    /* ---------- 5. fila de ataque ---------- */
    const yAta = VY + VH + 30;
    g.textAlign = 'left'; g.textBaseline = 'middle';
    g.font = '500 27px "Space Grotesk", system-ui, sans-serif';
    g.fillStyle = '#C9C2B2';
    g.fillText('Abrir esta puerta', M, yAta + 14);
    g.textAlign = 'right';
    g.font = '600 27px "Space Grotesk", system-ui, sans-serif';
    g.fillStyle = '#E0B25C';
    g.letterSpacing = '3px';
    g.fillText(d.etiqueta, W - M, yAta + 14);
    g.letterSpacing = '0px';

    /* ---------- 6. flavor ---------- */
    const yFlav = yAta + 62;
    g.textAlign = 'left';
    g.font = '400 26px "Space Grotesk", system-ui, sans-serif';
    g.fillStyle = '#CCC5B4';
    const palabras = d.flavor.split(' ');
    let linea = '', y = yFlav;
    for (const p of palabras) {
      const test = linea ? linea + ' ' + p : p;
      if (g.measureText(test).width > AN && linea) { g.fillText(linea, M, y); linea = p; y += 34; }
      else linea = test;
    }
    if (linea) g.fillText(linea, M, y);

    /* ---------- 7. pie ---------- */
    const yPie = H - M - 26;
    g.strokeStyle = 'rgba(247,243,234,.16)'; g.lineWidth = 1.5;
    g.beginPath(); g.moveTo(M, yPie - 30); g.lineTo(W - M, yPie - 30); g.stroke();

    g.textBaseline = 'middle';
    g.textAlign = 'left';
    g.font = '600 23px "Space Grotesk", system-ui, sans-serif';
    g.letterSpacing = '2px';
    g.fillStyle = d.rareza === 'legendaria' ? '#F3D992' : (d.rareza === 'rara' ? '#CFA9F0' : '#A9A296');
    g.fillText(NOMBRE_RAREZA[d.rareza] || 'COMÚN', M, yPie);

    g.textAlign = 'right';
    g.fillStyle = 'rgba(247,243,234,.72)';
    const nn = String(i + 1).padStart(2, '0'), tt = String(total).padStart(2, '0');
    g.fillText(`N.º ${nn}/${tt}`, W - M, yPie);
    g.letterSpacing = '0px';

    return c;
  }

  /* ---------- utilidades 3D compartidas ---------- */
  async function textura(d, i, total, escala) {
    const cv = await canvas(d, i, total);
    let src = cv;
    if (escala && escala < 1) {
      /* textura a menor resolución: menos memoria de GPU, misma nitidez en pantalla */
      src = document.createElement('canvas');
      src.width = Math.round(W * escala); src.height = Math.round(H * escala);
      src.getContext('2d').drawImage(cv, 0, 0, src.width, src.height);
    }
    const t = new THREE.CanvasTexture(src);
    t.colorSpace = THREE.SRGBColorSpace;
    t.generateMipmaps = false; t.minFilter = THREE.LinearFilter;
    t.anisotropy = 1;
    t.needsUpdate = true;
    return t;
  }

  /* entorno equirectangular procedural: sin metales negros */
  function entorno(renderer, tono) {
    const c = document.createElement('canvas');
    c.width = 1024; c.height = 512;
    const g = c.getContext('2d');
    const bg = g.createLinearGradient(0, 0, 0, 512);
    bg.addColorStop(0, '#2b2418');
    bg.addColorStop(0.42, '#14151a');
    bg.addColorStop(0.5, '#0b0c10');
    bg.addColorStop(1, '#05060a');
    g.fillStyle = bg; g.fillRect(0, 0, 1024, 512);
    /* manchas de luz: dos focos cálidos y uno frío */
    const focos = [[210, 150, 240, 'rgba(255,226,160,.95)'], [790, 190, 210, 'rgba(224,178,92,.85)'],
                   [520, 90, 170, 'rgba(150,190,255,.55)'], [980, 300, 150, tono || 'rgba(255,180,120,.35)']];
    for (const [x, y, r, col] of focos) {
      const rad = g.createRadialGradient(x, y, 2, x, y, r);
      rad.addColorStop(0, col); rad.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = rad;
      g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
    }
    const t = new THREE.CanvasTexture(c);
    t.mapping = THREE.EquirectangularReflectionMapping;
    t.colorSpace = THREE.SRGBColorSpace;
    const pm = new THREE.PMREMGenerator(renderer);
    const env = pm.fromEquirectangular(t).texture;
    pm.dispose(); t.dispose();
    return env;
  }


  /* entorno de estudio: cajas de luz de verdad (un metal refleja lo que tiene delante;
     con un degradado difuso el oro se ve como plastico marron) */
  function estudio(renderer) {
    const W = 2048, H = 1024;
    const c = document.createElement('canvas'); c.width = W; c.height = H;
    const g = c.getContext('2d');

    g.fillStyle = '#030407'; g.fillRect(0, 0, W, H);
    const cielo = g.createLinearGradient(0, 0, 0, H);
    cielo.addColorStop(0.00, '#23262e');
    cielo.addColorStop(0.40, '#0d0f14');
    cielo.addColorStop(0.50, '#07080c');
    cielo.addColorStop(0.62, '#0b0906');
    cielo.addColorStop(1.00, '#020203');
    g.fillStyle = cielo; g.fillRect(0, 0, W, H);

    /* cajas de luz: rectangulos nitidos difuminados lo justo */
    function caja(x, y, w, h, color, alfa, blur) {
      g.save();
      g.filter = 'blur(' + (blur || 26) + 'px)';
      g.globalAlpha = alfa;
      const gr = g.createLinearGradient(x, y, x, y + h);
      gr.addColorStop(0, color); gr.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = color;
      g.beginPath(); g.roundRect ? g.roundRect(x, y, w, h, Math.min(w, h) * .12) : g.rect(x, y, w, h);
      g.fill();
      g.restore();
    }

    caja(150, 40, 560, 300, '#fff6e2', 0.95, 34);      /* softbox principal, alto izquierda */
    caja(820, 0, 300, 210, '#ffedc9', 0.65, 30);       /* segundo foco, mas al centro */
    caja(1440, 90, 130, 700, '#ffeed2', 0.42, 26);     /* tira vertical, apenas mas fria */
    caja(1700, 40, 300, 380, '#fff6e4', 0.6, 34);      /* relleno derecha */
    caja(260, 880, 900, 90, '#ffcf94', 0.32, 34);      /* rebote calido del suelo */
    /* softbox frontal: en equirect son los dos bordes; sin el, la cara plana sale mate */
    caja(-140, 70, 380, 620, '#fff6e0', 0.85, 40);
    caja(1820, 70, 380, 620, '#fff6e0', 0.85, 40);
    caja(1240, 930, 700, 70, '#ffd9a8', 0.22, 30);

    /* el especular que da vida al foil: una luna blanca pura */
    g.save();
    g.filter = 'blur(6px)'; g.globalAlpha = 1;
    const luna = g.createRadialGradient(980, 260, 0, 980, 260, 46);
    luna.addColorStop(0, '#ffffff'); luna.addColorStop(.5, 'rgba(255,252,244,.85)');
    luna.addColorStop(1, 'rgba(255,245,225,0)');
    g.fillStyle = luna; g.beginPath(); g.arc(980, 260, 46, 0, Math.PI * 2); g.fill();
    g.restore();

    const t = new THREE.CanvasTexture(c);
    t.mapping = THREE.EquirectangularReflectionMapping;
    t.colorSpace = THREE.SRGBColorSpace;
    const pm = new THREE.PMREMGenerator(renderer);
    const env = pm.fromEquirectangular(t).texture;
    pm.dispose(); t.dispose();
    return env;
  }

  /* sprite de resplandor redondo, para puntos/halos */
  function glow(size, color) {
    const c = document.createElement('canvas');
    c.width = c.height = size || 128;
    const g = c.getContext('2d');
    const rad = g.createRadialGradient(c.width / 2, c.height / 2, 0, c.width / 2, c.height / 2, c.width / 2);
    rad.addColorStop(0, 'rgba(255,255,255,1)');
    rad.addColorStop(0.18, color || 'rgba(255,230,170,.95)');
    rad.addColorStop(0.55, 'rgba(224,178,92,.32)');
    rad.addColorStop(1, 'rgba(224,178,92,0)');
    g.fillStyle = rad; g.fillRect(0, 0, c.width, c.height);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }

  window.CARTA = { preparar, canvas, textura, entorno, estudio, glow, W, H };
})();
