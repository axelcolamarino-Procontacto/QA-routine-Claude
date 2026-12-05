/* Motor de la presentación de un agente: navegación, escala, avatar que viaja y mira, puntos de
   navegación y el puente con la presentación maestra (armar_maestra.py). Genérico: no nombra a
   ningún agente. Lo usa armar_deck.py tal cual. */
(function () {
  var laminas = Array.prototype.slice.call(document.querySelectorAll('section'));
  var i = 0, previo = null, mira = { t: null, k: 0 };
  var av = document.getElementById('avatar');
  var quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;

  function pos(el) {
    var s = laminas[i].getBoundingClientRect(), r = el.getBoundingClientRect();
    return { x: (r.left - s.left) / s.width * 1920, y: (r.top - s.top) / s.height * 1080, w: r.width / s.width * 1920 };
  }
  // En la portada el avatar ocupa su lugar; en las demás va a su .slot-avatar o al rincón de abajo a la derecha.
  function destino() {
    var slot = laminas[i].querySelector(i === 0 ? '#avatar-slot' : '.slot-avatar');
    if (slot) { var p = pos(slot); return { x: p.x, y: p.y, s: p.w / 260 }; }
    return { x: 1920 - 128 - 120 - 24 - 96, y: 1080 - 128, s: 96 / 260 };
  }
  function css(p) { return 'translate(' + p.x + 'px,' + p.y + 'px) scale(' + p.s + ')'; }
  function mirarA(x, y) {
    var r = Math.sqrt(x * x + y * y); if (r > 1) { x /= r; y /= r; }
    var m = av && av.querySelector('.mov'); if (!m) return;
    m.style.setProperty('--px', (x * 10).toFixed(1) + 'px'); m.style.setProperty('--py', (y * 7).toFixed(1) + 'px');
  }
  function pararMirada() {
    clearTimeout(mira.t); window.__mira = false;
    document.querySelectorAll('.obj.mira').forEach(function (e) { e.classList.remove('mira'); });
    mirarA(0, 0);
  }
  // Mira uno por uno, cada 5 segundos, los bloques marcados para resaltar y los ilumina.
  function mirarSiguiente() {
    var lam = i, objs = laminas[i].querySelectorAll('.obj');
    if (!objs.length || !av) return;
    var el = objs[mira.k % objs.length]; mira.k++;
    var a = av.getBoundingClientRect(), r = el.getBoundingClientRect();
    var dx = r.left + r.width / 2 - (a.left + a.width / 2), dy = r.top + r.height / 2 - (a.top + a.height / 2);
    mirarA(Math.max(-1, Math.min(1, dx / (a.width * 2.5))), Math.max(-1, Math.min(1, dy / (a.height * 1.8))));
    document.querySelectorAll('.obj.mira').forEach(function (e) { e.classList.remove('mira'); });
    setTimeout(function () { if (i === lam) { el.classList.remove('mira'); void el.offsetWidth; el.classList.add('mira'); } }, 600);
    mira.t = setTimeout(mirarSiguiente, 5000);
  }
  function acomodar() {
    if (!av) return;
    var d = destino();
    pararMirada();
    var lejos = previo && (Math.abs(previo.x - d.x) + Math.abs(previo.y - d.y) > 6 || Math.abs(previo.s - d.s) > 0.01);
    if (lejos && !quieto && av.animate) {
      var dx = d.x - previo.x, dy = d.y - previo.y, len = Math.sqrt(dx * dx + dy * dy) || 1;
      var nx = dy / len, ny = -dx / len, kf = [], bulto = Math.min(110, len * 0.18);
      for (var n = 0; n <= 14; n++) {
        var t = n / 14, arco = Math.sin(Math.PI * t) * bulto;
        var p = { x: previo.x + dx * t + nx * arco, y: previo.y + dy * t + ny * arco, s: previo.s + (d.s - previo.s) * t };
        kf.push({ transform: css(p) + ' rotate(' + (Math.sin(Math.PI * 2 * t) * 7).toFixed(2) + 'deg)', offset: t });
      }
      av.animate(kf, { duration: 1500, easing: 'cubic-bezier(.45,.05,.3,1)' });
    }
    av.style.transform = css(d);
    previo = d;
    if (i > 0 && !quieto) {
      window.__mira = true; mira.k = 0;
      mira.t = setTimeout(mirarSiguiente, laminas[i].classList.contains('l-dm') ? 4200 : (lejos ? 1900 : 700));
    }
  }
  function escalar() {
    var esc = document.getElementById('escenario'), act = laminas[i], pista = document.getElementById('pista');
    function fijar(k) { act.style.setProperty('zoom', k); act.style.setProperty('width', (1920 / k) + 'px', 'important'); act.style.setProperty('height', 'auto', 'important'); }
    fijar(1);
    // Si el contenido no entra en 1080, se achica la lámina entera (búsqueda binaria del zoom).
    if (act.offsetHeight > 1080) {
      var lo = 0.45, hi = 1, k;
      for (var n = 0; n < 14; n++) { k = (lo + hi) / 2; fijar(k); if (act.offsetHeight * k <= 1080) lo = k; else hi = k; }
      fijar(lo);
    }
    var z = parseFloat(act.style.zoom) || 1;
    act.style.setProperty('height', (1080 / z) + 'px', 'important');
    pista.style.height = '1080px';
    var k2 = Math.min(esc.clientWidth / 1920, esc.clientHeight / 1080);
    pista.style.transform = 'translate(' + ((esc.clientWidth - 1920 * k2) / 2) + 'px,' + ((esc.clientHeight - 1080 * k2) / 2) + 'px) scale(' + k2 + ')';
  }
  // El lazo punteado de la portada va del centro de un paso al de otro (data-desde / data-hasta, base 1).
  function lazo() {
    var r = document.querySelector('#flujo .retorno'); if (!r) return;
    var p = document.querySelectorAll('#flujo .paso'), a = p[(+r.dataset.desde || 1) - 1], b = p[(+r.dataset.hasta || 2) - 1];
    if (!a || !b) return;
    var c = function (el) { return el.offsetLeft + el.offsetWidth / 2; }, x1 = Math.min(c(a), c(b)), x2 = Math.max(c(a), c(b));
    r.style.left = x1 + 'px'; r.style.width = (x2 - x1) + 'px';
  }
  var pts = [];
  function puntos() {
    var b = document.getElementById('barra'); if (!b) return;
    if (laminas.length < 2) { b.style.display = 'none'; return; }
    laminas.forEach(function (_, j) {
      var p = document.createElement('i'); p.className = 'pt'; p.setAttribute('role', 'button');
      p.setAttribute('aria-label', 'Lámina ' + (j + 1)); p.onclick = function () { ir(j - i); };
      b.appendChild(p); pts.push(p);
    });
  }
  function pintar() {
    laminas.forEach(function (s, n) { s.classList.toggle('activa', n === i); });
    pts.forEach(function (p, q) { p.classList.toggle('on', q === i); });
    escalar(); acomodar(); if (i === 0) lazo();
  }
  function ir(d) {
    var n = Math.min(laminas.length - 1, Math.max(0, i + d)); if (n === i) return;
    document.body.classList.toggle('atras', d < 0); i = n; pintar();
  }

  // Avatar que sigue apenas el cursor cuando no está mirando un bloque.
  if (av && !quieto) addEventListener('mousemove', function (e) {
    if (window.__mira) return;
    var r = av.getBoundingClientRect();
    mirarA(Math.max(-1, Math.min(1, (e.clientX - r.left - r.width / 2) / 600)), Math.max(-1, Math.min(1, (e.clientY - r.top - r.height / 2) / 600)));
  });

  // Puente con la presentación maestra: si esta presentación vive dentro de otra, las teclas y el
  // deslizamiento pasan por la maestra para poder saltar de un agente al siguiente.
  window.__deck = {
    idx: function () { return i; },
    total: function () { return laminas.length; },
    mover: function (d) { ir(d); },
    reiniciar: function () { var s = document.querySelector('section.activa'); if (s) { s.classList.remove('activa'); void s.offsetWidth; } pintar(); }
  };
  var P = null; try { P = window.parent !== window && window.parent.__maestro; } catch (e) { P = null; }
  function adelante() { if (P) P.sig(); else ir(1); }
  function atras() { if (P) P.ant(); else ir(-1); }
  document.addEventListener('keydown', function (e) {
    var k = e.key;
    if (k === 'ArrowRight' || k === 'PageDown' || k === ' ') { e.preventDefault(); adelante(); }
    else if (k === 'ArrowLeft' || k === 'PageUp') { e.preventDefault(); atras(); }
  }, true);
  var x0 = 0, y0 = 0, t0 = 0;
  document.addEventListener('touchstart', function (e) { var t = e.changedTouches[0]; x0 = t.clientX; y0 = t.clientY; t0 = Date.now(); try { window.parent.__mueve && window.parent.__mueve(); } catch (er) {} }, { passive: true });
  document.addEventListener('touchend', function (e) { var t = e.changedTouches[0], dx = t.clientX - x0, dy = t.clientY - y0; if (Date.now() - t0 < 700 && Math.abs(dx) > 70 && Math.abs(dy) < 60) { if (dx < 0) adelante(); else atras(); } }, { passive: true });
  document.addEventListener('mousemove', function () { try { window.parent.__mueve && window.parent.__mueve(); } catch (er) {} });

  addEventListener('resize', function () { escalar(); acomodar(); });
  puntos(); pintar();
  // #s=N abre directo en la lámina N (base 1).
  var m = /s=(\d+)/.exec(location.hash || ''); if (m) ir(+m[1] - 1);
})();
