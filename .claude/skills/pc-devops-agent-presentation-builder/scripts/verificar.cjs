#!/usr/bin/env node
/* Prueba de humo de una presentación (o de la maestra) en un navegador real, antes de publicar.

   Uso:  node verificar.cjs presentacion.html [carpeta_capturas]

   Abre el HTML a 1920x1080, recorre todas las láminas con la flecha del teclado y revisa:
   - que no haya errores de JavaScript;
   - que cada lámina entre en 1080 sin achicarse de más (zoom < 0,7 = sobra texto);
   - que haya un punto de navegación por lámina y que el clic cambie de lámina;
   - en una maestra, que se llegue a la última presentación.
   Guarda una captura por lámina si se pasa la carpeta. Sale con 1 si algo falla.
   Necesita Playwright (require('playwright')); si no está: npm i playwright && npx playwright install chromium. */
const path = require('path'), fs = require('fs');
const { chromium } = require('playwright');

(async () => {
  const [ruta, capt] = process.argv.slice(2);
  if (!ruta) { console.log('Uso: node verificar.cjs presentacion.html [carpeta_capturas]'); process.exit(2); }
  if (capt) fs.mkdirSync(capt, { recursive: true });
  const fallas = [], avisos = [];
  const nav = await chromium.launch();
  const pag = await nav.newPage({ viewport: { width: 1920, height: 1132 } });
  pag.on('pageerror', e => fallas.push('error de JavaScript: ' + e.message));
  await pag.goto('file://' + path.resolve(ruta));
  await pag.waitForTimeout(1500);
  const maestra = await pag.evaluate(() => typeof window.__maestro === 'object');
  const deck = () => maestra ? pag.frames()[pag.frames().length - 1] : pag.mainFrame();
  const estado = () => deck().evaluate(() => {
    const s = document.querySelector('section.activa');
    return { i: window.__deck.idx(), t: window.__deck.total(), id: s ? (s.dataset.section || '') : '',
             z: parseFloat(s && s.style.zoom) || 1, ptos: document.querySelectorAll('#barra i.pt').length, barra: !!document.querySelector('#barra'),
             d: window.parent.__maestro ? window.parent.__maestro.deck() : 0 };
  });
  const vistos = new Set(); let n = 0;
  for (let k = 0; k < 80; k++) {
    const e = await estado(), clave = e.d + ':' + e.i;
    if (vistos.has(clave)) break;
    vistos.add(clave); n++;
    const nombre = `presentación ${e.d + 1} · lámina ${e.i + 1}/${e.t} «${e.id.slice(0, 60)}»`;
    if (e.z < 0.7) avisos.push(`${nombre}: se achica a ${Math.round(e.z * 100)}% para entrar; sobra texto`);
    if (e.t > 1 && e.barra && e.ptos !== e.t) fallas.push(`${nombre}: hay ${e.ptos} puntos de navegación y ${e.t} láminas`);
    if (capt) { if (await deck().evaluate(() => !!document.querySelector('section.activa.l-dm'))) await pag.waitForTimeout(4500);
      await pag.screenshot({ path: path.join(capt, `${String(n).padStart(2, '0')}-d${e.d + 1}-l${e.i + 1}.png`) });
    }
    await pag.keyboard.press('ArrowRight');
    // Espera a que cambie de lámina (la transición entre presentaciones de la maestra tarda ~5 s).
    for (let w = 0; w < 40; w++) {
      await pag.waitForTimeout(300);
      try {
        // En la maestra, mientras dura la transición conviven dos marcos: se espera a que quede uno.
        if (maestra && (await pag.evaluate(() => document.querySelectorAll('iframe.deck').length)) !== 1) continue;
        const e2 = await estado(); if (e2.d + ':' + e2.i !== clave) break;
      } catch (er) { /* el marco se está cambiando */ }
    }
    await pag.waitForTimeout(900);
  }
  if (!maestra && (await estado()).ptos) {
    await pag.evaluate(() => document.querySelector('#barra i.pt').click());
    await pag.waitForTimeout(400);
    if ((await estado()).i !== 0) fallas.push('el primer punto de navegación no vuelve a la lámina 1');
  } else {
    const total = await pag.evaluate(() => DECKS.length), e = await estado();
    if (e.d !== total - 1) fallas.push(`la maestra no llegó a la última presentación (${e.d + 1} de ${total})`);
  }
  await nav.close();
  console.log('Láminas recorridas: ' + n);
  avisos.forEach(a => console.log('AVISO  ' + a));
  fallas.forEach(f => console.log('FALLA  ' + f));
  console.log(fallas.length ? 'CON FALLAS' : 'OK');
  process.exit(fallas.length ? 1 : 0);
})();
