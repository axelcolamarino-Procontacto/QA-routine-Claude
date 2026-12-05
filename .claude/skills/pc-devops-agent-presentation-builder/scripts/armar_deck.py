#!/usr/bin/env python3
"""Arma la presentación HTML de un agente a partir de una especificación JSON.

Uso:
    python3 armar_deck.py especificacion.json salida.html

La especificación está descrita en references/especificacion.md. El HTML que sale es un solo
archivo autocontenido (CSS, JS e imágenes embebidas), listo para publicar en el gestor de
artefactos o para unir con otras presentaciones con armar_maestra.py.
"""
import base64
import colorsys
import html
import json
import mimetypes
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(AQUI, "..", "assets")

# Tono (0-360) de cada paleta con nombre. Las tres primeras son las de los agentes existentes.
PALETAS = {"turquesa": 165, "ambar": 28, "violeta": 255, "azul": 212, "rojo": 355,
           "verde": 140, "rosa": 320, "dorado": 45}
COLORES_CHIP = {"verde", "rojo", "amarillo", "azul", "celeste", "gris", "violeta"}
ESTILOS_BOTON = {"primario", "peligro", "normal"}


class ErrorSpec(Exception):
    pass


# ---------- paleta ----------
def _hsl(h, s, l):
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, l / 100, s / 100)
    return "#%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255))


def tono(valor):
    """Nombre de paleta o color #RRGGBB -> tono 0-360."""
    v = str(valor or "turquesa").strip().lower()
    if v in PALETAS:
        return PALETAS[v]
    m = re.fullmatch(r"#?([0-9a-f]{6})", v)
    if not m:
        raise ErrorSpec("paleta: usa un nombre (%s) o un color #RRGGBB, no '%s'" % (", ".join(PALETAS), valor))
    r, g, b = (int(m.group(1)[k:k + 2], 16) / 255 for k in (0, 2, 4))
    h, _, _ = colorsys.rgb_to_hls(r, g, b)
    return round(h * 360)


def paleta(valor):
    """Todos los colores de la presentación salen de un solo tono (misma receta que los agentes)."""
    h = tono(valor)
    c = {
        "fondo0": _hsl(h, 35, 6), "fondo1": _hsl(h, 41, 13.5), "fondo2": _hsl(h, 43, 21),
        "base": _hsl(h, 28, 8.6), "tarjeta": _hsl(h, 37, 14), "tarjeta2": _hsl(h, 42, 22),
        "borde": _hsl(h, 36, 26), "acento": _hsl(h, 57, 57), "claro": _hsl(h, 100, 77),
        "texto": _hsl(h, 50, 96), "texto2": _hsl(h, 44, 82), "tenue": _hsl(h, 30, 75),
        "etiqueta": _hsl(h, 26, 62), "pie": _hsl(h, 23, 56),
    }
    r, g, b = (int(c["claro"][k:k + 2], 16) for k in (1, 3, 5))
    c["brillo"] = "rgba(%d,%d,%d,.55)" % (r, g, b)
    c["brillo2"] = "rgba(%d,%d,%d,.16)" % (r, g, b)
    return c


# ---------- utilidades ----------
def esc(t):
    return html.escape(str(t if t is not None else ""), quote=True)


def marcas(t):
    """Texto con marcas mínimas -> HTML seguro. **negrita**, `código`, @[Persona], [[enlace]],
    {color:texto} = chip. Todo lo demás se escapa."""
    s = esc(t)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`(.+?)`", r'<span class="cod">\1</span>', s)
    s = re.sub(r"@\[(.+?)\]", r'<span class="men">@\1</span>', s)
    s = re.sub(r"\[\[(.+?)\]\]", r'<span class="lnk">\1</span>', s)

    def chip(m):
        if m.group(1) not in COLORES_CHIP:
            return m.group(0)
        return '<span class="chip %s">%s</span>' % (m.group(1), m.group(2))
    s = re.sub(r"\{([a-z]+):(.+?)\}", chip, s)
    return s.replace("\n", "<br>")


def data_uri(ruta, base):
    p = ruta if os.path.isabs(ruta) else os.path.join(base, ruta)
    if not os.path.isfile(p):
        raise ErrorSpec("no encuentro la imagen '%s'" % ruta)
    tipo = mimetypes.guess_type(p)[0] or "image/png"
    with open(p, "rb") as f:
        return "data:%s;base64,%s" % (tipo, base64.b64encode(f.read()).decode())


def iniciales(nombre):
    pal = [w for w in re.findall(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]+", nombre or "") if w.lower() not in ("agente", "agent", "de", "del", "la", "el")]
    return ("".join(w[0] for w in pal[:2]) or "AG").upper()


def svg_isotipo(nombre, c):
    """Isotipo por defecto cuando no hay imagen: cuadro con el degradé de la paleta y las iniciales."""
    s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 260"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
         '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>'
         '<rect width="260" height="260" fill="url(#g)"/><circle cx="130" cy="112" r="62" fill="none" stroke="%s" stroke-width="6" opacity=".55"/>'
         '<text x="130" y="134" text-anchor="middle" font-family="IBM Plex Sans,Verdana,sans-serif" font-size="66" font-weight="700" fill="%s">%s</text>'
         '<text x="130" y="222" text-anchor="middle" font-family="IBM Plex Sans,Verdana,sans-serif" font-size="22" letter-spacing="4" fill="%s">AGENTE</text></svg>'
         % (c["tarjeta2"], c["fondo0"], c["claro"], c["texto"], esc(iniciales(nombre)), c["tenue"]))
    return "data:image/svg+xml;base64," + base64.b64encode(s.encode()).decode()


def svg_persona(nombre):
    s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 52 52"><rect width="52" height="52" rx="10" fill="#4A5568"/>'
         '<text x="26" y="33" text-anchor="middle" font-family="Verdana,sans-serif" font-size="19" font-weight="700" fill="#fff">%s</text></svg>'
         % esc(iniciales(nombre)))
    return "data:image/svg+xml;base64," + base64.b64encode(s.encode()).decode()


# ---------- bloques de Slack ----------
def bloque(b, ctx):
    t = b.get("tipo")
    if t == "texto":
        h = '<p class="s-texto">%s</p>' % marcas(b.get("texto"))
    elif t == "titulo":
        h = '<p class="s-titulo">%s</p>' % marcas(b.get("texto"))
    elif t == "nota":
        h = '<p class="s-nota">%s</p>' % marcas(b.get("texto"))
    elif t == "chips":
        out = []
        for ch in b.get("chips", []):
            txt, col = (ch + ["gris"])[:2] if isinstance(ch, list) else (ch, "gris")
            if col not in COLORES_CHIP:
                raise ErrorSpec("chip '%s': color '%s' no existe (%s)" % (txt, col, ", ".join(sorted(COLORES_CHIP))))
            out.append('<span class="chip %s">%s</span>' % (col, esc(txt)))
        h = '<div class="chips">%s</div>' % "".join(out)
    elif t == "botones":
        out = []
        for bt in b.get("botones", []):
            txt, est = (bt + ["normal"])[:2] if isinstance(bt, list) else (bt, "normal")
            if est not in ESTILOS_BOTON:
                raise ErrorSpec("botón '%s': estilo '%s' no existe (primario, peligro, normal)" % (txt, est))
            out.append('<span class="btn %s">%s</span>' % (est, esc(txt)))
        h = '<div class="btns">%s</div>' % "".join(out)
    elif t == "tabla":
        cols = b.get("columnas") or []
        anchos = b.get("anchos") or [1] * len(cols)
        if len(anchos) != len(cols):
            raise ErrorSpec("tabla: 'anchos' tiene que tener un valor por columna")
        fila = lambda celdas, th: '<div class="tf%s">%s</div>' % (" th" if th else "", "".join(
            '<div style="--f:%s">%s</div>' % (anchos[k], marcas(v)) for k, v in enumerate(celdas)))
        filas = []
        for f in b.get("filas", []):
            if len(f) != len(cols):
                raise ErrorSpec("tabla: la fila %s no tiene %d celdas" % (f, len(cols)))
            filas.append(fila(f, False))
        h = '<div class="tabla">%s%s</div>' % (fila(cols, True), "".join(filas))
    elif t == "desplegable":
        ab = bool(b.get("abierto"))
        h = '<div class="desp"><div class="dt">%s<span>%s</span></div>%s</div>' % (
            marcas(b.get("titulo")), "&#8963;" if ab else "&#8964;",
            '<p class="dd">%s</p>' % marcas(b.get("texto")) if ab and b.get("texto") else "")
    elif t == "respuestas":
        n = int(b.get("n", 1))
        h = '<p class="resp">%d %s</p>' % (n, "respuesta" if n == 1 else "respuestas")
    else:
        raise ErrorSpec("bloque desconocido '%s' (texto, titulo, nota, chips, botones, tabla, desplegable, respuestas)" % t)
    return '<div class="obj">%s</div>' % h if b.get("resaltar") else h


def mensaje(m, ctx):
    autor = m.get("autor", "agente")
    if autor == "agente":
        nombre, av, app = ctx["nombre_slack"], ctx["av_agente"], True
    else:
        nombre = ctx["persona"] if autor == "persona" else autor
        av, app = ctx["av_persona"] if autor == "persona" else svg_persona(nombre), False
    cab = '<p class="quien"><b>%s</b> %s<span class="hora">%s</span></p>' % (
        esc(nombre), '<span class="app">Aplicación</span> ' if app else "", esc(m.get("hora", "")))
    cuerpo = "".join(bloque(b, ctx) for b in m.get("bloques", []))
    return '<div class="msg"><img class="av" src="%s" alt=""><div class="cuerpo-m">%s%s</div></div>' % (av, cab, cuerpo)


# ---------- láminas ----------
def cabecera(l):
    return '<div class="cab"><p class="ceja">%s</p><h2>%s</h2></div>' % (esc(l.get("ceja", "")), marcas(l.get("titulo", "")))


def logo_html(lg, ctx):
    if not lg:
        return ""
    if lg in ctx["logos"]:
        return '<span class="logo">%s</span>' % ctx["logos"][lg]
    return '<span class="logo img"><img src="%s" alt=""></span>' % data_uri(lg, ctx["base"])


def l_portada(l, ctx, n, total):
    pasos = l.get("pasos") or []
    if not 2 <= len(pasos) <= 6:
        raise ErrorSpec("portada: el flujo lleva entre 2 y 6 pasos (tiene %d)" % len(pasos))
    ciclo = 1.6 * len(pasos) + 1.6
    partes = []
    for k, p in enumerate(pasos):
        if k:
            partes.append('<div class="con" style="--d:%.1fs"><span class="lin"></span><span class="punta"></span><span class="viaja"></span></div>' % (k * 1.6 - 0.8))
        logos = p.get("logos") or ([p["logo"]] if p.get("logo") else [])
        partes.append('<div class="paso%s" style="--d:%.1fs"><span class="num">%d</span>%s<p class="et">%s</p><h3>%s</h3><p class="tx">%s</p></div>' % (
            " dest" if p.get("destacado") else "", k * 1.6, k + 1, "".join(logo_html(x, ctx) for x in logos[:2]),
            esc(p.get("etiqueta", "")), esc(p.get("titulo", "")), marcas(p.get("texto", ""))))
    ret = l.get("retorno")
    ret_html = ""
    if ret:
        for c in ("desde", "hasta"):
            if not 1 <= int(ret.get(c, 0)) <= len(pasos):
                raise ErrorSpec("portada.retorno.%s tiene que ser un número de paso entre 1 y %d" % (c, len(pasos)))
        ret_html = '<div class="retorno" data-desde="%d" data-hasta="%d"><span>%s</span></div>' % (
            int(ret["desde"]), int(ret["hasta"]), esc(ret.get("texto", "")))
    return ('<section class="portada" data-section="%s"><div class="top"><div id="avatar-slot" style="width:260px;height:260px;flex:none"></div>'
            '<div class="txt"><p class="ceja">%s</p><h1>%s</h1><p class="lede">%s</p></div></div>'
            '<div id="flujo"%s style="--ciclo:%.1fs"><div class="fila">%s</div>%s</div>%s</section>') % (
        esc(l.get("seccion", "Qué es " + ctx["agente"])), esc(ctx["ceja"]), esc(ctx["agente"]), marcas(ctx["descripcion"]),
        "" if ret else ' class="sin-retorno"', ciclo, "".join(partes), ret_html, pies(l, n, total))


def l_slack(l, ctx, n, total):
    msgs = l.get("mensajes") or []
    if not msgs:
        raise ErrorSpec("lámina slack '%s' sin mensajes" % l.get("titulo"))
    slot = '<div class="slot-avatar"></div>' if l.get("avatar_en_lamina", True) else ""
    return '<section class="l-slack" data-section="%s">%s<div class="slack">%s%s</div>%s</section>' % (
        esc(l.get("titulo", "")), cabecera(l), "".join(mensaje(m, ctx) for m in msgs), slot, pies(l, n, total))


def l_tarjetas(l, ctx, n, total):
    ts = l.get("tarjetas") or []
    cols = int(l.get("columnas") or min(3, max(1, len(ts))))
    out = "".join('<div class="tarj%s">%s<p class="et">%s</p><h3>%s</h3><p class="tx">%s</p></div>' % (
        " dest obj" if t.get("destacado") else " obj", "", esc(t.get("etiqueta", "")), esc(t.get("titulo", "")), marcas(t.get("texto", ""))) for t in ts)
    return '<section class="l-tarjetas" data-section="%s">%s<div class="grilla" style="grid-template-columns:repeat(%d,1fr)">%s</div>%s</section>' % (
        esc(l.get("titulo", "")), cabecera(l), cols, out, pies(l, n, total))


def l_dm(l, ctx, n, total):
    pedidos = l.get("pedidos") or []
    if not pedidos:
        raise ErrorSpec("lámina dm sin 'pedidos'")
    items = ['<p class="dmi s-texto" style="--n:-1">%s</p>' % marcas(l.get("intro", "Por mensaje directo pueden escribirme sin mencionarme. Estas son las solicitudes que atiendo:"))]
    for k, p in enumerate(pedidos):
        items.append('<div class="obj dmi" style="--n:%d"><p class="dmt"><b>%s</b>%s</p>%s</div>' % (
            k, esc(p.get("titulo", "")), ' — <span class="cod">%s</span>' % esc(p["ejemplo"]) if p.get("ejemplo") else "",
            '<p class="dmd">%s</p>' % marcas(p["detalle"]) if p.get("detalle") else ""))
    if l.get("cierre"):
        items.append('<p class="dmi s-nota" style="--n:%d;font-size:24px">%s</p>' % (len(pedidos), marcas(l["cierre"])))
    ns = esc(ctx["nombre_slack"])
    return ('<section class="l-dm" data-section="%s">%s<div class="dm"><div class="barra-dm"><img src="%s" alt=""><b>%s</b><i></i><span>Mensaje directo</span></div>'
            '<div class="charla"><div class="msg m1"><img class="av" src="%s" alt=""><div class="cuerpo-m"><p class="quien"><b>%s</b> <span class="hora">%s</span></p><p class="s-texto">%s</p></div></div>'
            '<div class="tipea"><span class="pt"></span><span class="pt" style="animation-delay:.15s"></span><span class="pt" style="animation-delay:.3s"></span><p>%s está escribiendo…</p></div>'
            '<div class="msg m2"><img class="av" src="%s" alt=""><div class="cuerpo-m"><p class="quien"><b>%s</b> <span class="app">Aplicación</span> <span class="hora">%s</span></p>%s</div></div></div>'
            '<div class="slot-avatar" style="top:300px"></div></div>%s</section>') % (
        esc(l.get("titulo", "")), cabecera(l), ctx["av_agente"], ns, ctx["av_persona"], esc(ctx["persona"]), esc(l.get("hora", "10:41")),
        marcas(l.get("pregunta", "Hola, ¿qué te puedo pedir?")), ns, ctx["av_agente"], ns, esc(l.get("hora", "10:41")), "".join(items), pies(l, n, total))


def pies(l, n, total):
    return '%s<p class="pag">%d / %d</p>' % ('<p class="pie">%s</p>' % marcas(l["pie"]) if l.get("pie") else "", n, total)


TIPOS = {"portada": l_portada, "slack": l_slack, "tarjetas": l_tarjetas, "dm": l_dm}


def armar(spec, base):
    for k in ("agente", "descripcion", "laminas"):
        if not spec.get(k):
            raise ErrorSpec("falta '%s' en la especificación" % k)
    laminas = spec["laminas"]
    if laminas[0].get("tipo") != "portada":
        raise ErrorSpec("la primera lámina tiene que ser tipo 'portada'")
    c = paleta(spec.get("paleta"))
    with open(os.path.join(ASSETS, "logos.json"), encoding="utf-8") as f:
        logos = json.load(f)
    persona = (spec.get("persona") or {}).get("nombre") or "Persona del equipo"
    ctx = {
        "agente": spec["agente"], "descripcion": spec["descripcion"], "ceja": spec.get("ceja", "ProContacto · Agentes"),
        "nombre_slack": spec.get("nombre_slack") or spec["agente"], "persona": persona, "logos": logos, "base": base,
        "av_agente": data_uri(spec["avatar"], base) if spec.get("avatar") else svg_isotipo(spec["agente"], c),
        "av_persona": data_uri(spec["persona"]["avatar"], base) if (spec.get("persona") or {}).get("avatar") else svg_persona(persona),
    }
    total = len(laminas)
    secciones = []
    for n, l in enumerate(laminas, 1):
        fn = TIPOS.get(l.get("tipo"))
        if not fn:
            raise ErrorSpec("lámina %d: tipo '%s' no existe (%s)" % (n, l.get("tipo"), ", ".join(TIPOS)))
        secciones.append(fn(l, ctx, n, total))
    with open(os.path.join(ASSETS, "deck.css"), encoding="utf-8") as f:
        css = f.read()
    with open(os.path.join(ASSETS, "deck.js"), encoding="utf-8") as f:
        js = f.read()
    vars_css = ":root{" + "".join("--c-%s:%s;" % (k, v) for k, v in c.items()) + "}"
    paleta_maestra = json.dumps([c["base"], c["tarjeta"], c["acento"], c["claro"], c["texto"]])
    titulo = spec.get("titulo") or "%s · ProContacto" % spec["agente"]
    return ("<!DOCTYPE html>\n<html lang=\"es\"><head><meta charset=\"utf-8\"><meta name=\"color-scheme\" content=\"dark\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            "<meta name=\"pc-paleta\" content='%s'><title>%s</title>"
            "<link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap\">"
            "<style>%s\n%s</style></head><body><div id=\"escenario\"><div id=\"pista\">%s"
            "<div id=\"avatar\" aria-label=\"Isotipo de %s\"><div class=\"aura\"></div><div class=\"cuerpo\"><div class=\"mov\"><img src=\"%s\" alt=\"Isotipo de %s\"></div></div>"
            "<b class=\"chispa c1\"></b><b class=\"chispa c2\"></b><b class=\"chispa c3\"></b></div></div></div>"
            "<div id=\"barra\"></div><script>%s</script></body></html>\n") % (
        paleta_maestra, esc(titulo), vars_css, css, "\n".join(secciones), esc(spec["agente"]), ctx["av_agente"], esc(spec["agente"]), js)


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as f:
            spec = json.load(f)
        salida = armar(spec, os.path.dirname(os.path.abspath(argv[1])))
    except (ErrorSpec, json.JSONDecodeError) as e:
        print("ERROR en la especificación: %s" % e, file=sys.stderr)
        return 1
    with open(argv[2], "w", encoding="utf-8") as f:
        f.write(salida)
    print("OK %s (%d láminas, %d KB)" % (argv[2], len(spec["laminas"]), len(salida) // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
