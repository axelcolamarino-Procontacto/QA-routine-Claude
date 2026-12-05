#!/usr/bin/env python3
"""Une varias presentaciones de agentes (hechas con armar_deck.py) en UNA presentación maestra:
se avanza lámina por lámina y, al terminar una presentación, la siguiente entra con la transición
de «polvo» con los colores de cada agente.

Uso:
    python3 armar_maestra.py --titulo "Agentes de ProContacto" salida.html deck1.html deck2.html ...

Para sumar presentaciones a una maestra que ya existe (por ejemplo, la publicada en el gestor):
    python3 armar_maestra.py --desde-maestra vieja.html salida.html nuevo.html
Las presentaciones de la vieja quedan primero, en su orden, y las nuevas se agregan al final.

El orden de los archivos es el orden de la maestra. #d=N&s=M en el link abre directo en la
presentación N (base 0) y la lámina M.
"""
import argparse
import base64
import json
import os
import re
import sys

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
GRIS = ["#FBFAF6", "#F1EFE8", "#E4E1D6", "#111111", "#6B6A63"]


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--titulo", default="Agentes de ProContacto")
    ap.add_argument("salida")
    ap.add_argument("--desde-maestra", help="maestra existente cuyas presentaciones van primero")
    ap.add_argument("decks", nargs="+")
    a = ap.parse_args(argv[1:])
    decks, paletas = [], []
    if a.desde_maestra:
        with open(a.desde_maestra, encoding="utf-8") as f:
            vieja = f.read()
        md = re.search(r"var DECKS=(\[.*?\]);", vieja, re.S)
        mp = re.search(r"var PALETAS=(\[.*?\]);", vieja, re.S)
        if not md:
            print("ERROR: %s no es una maestra (no tiene DECKS)" % a.desde_maestra, file=sys.stderr)
            return 1
        decks = json.loads(md.group(1))
        paletas = json.loads(mp.group(1)) if mp else []
        paletas = (paletas + [GRIS] * len(decks))[:len(decks)]
    if len(decks) + len(a.decks) < 2:
        print("ERROR: la maestra une al menos 2 presentaciones", file=sys.stderr)
        return 1
    for p in a.decks:
        with open(p, encoding="utf-8") as f:
            h = f.read()
        if "window.__deck" not in h:
            print("ERROR: %s no tiene el puente __deck (¿la armaste con armar_deck.py?)" % p, file=sys.stderr)
            return 1
        m = re.search(r"<meta name=\"pc-paleta\" content='(\[.*?\])'>", h)
        paletas.append(json.loads(m.group(1)) if m else GRIS)
        decks.append(base64.b64encode(h.encode("utf-8")).decode())
    with open(os.path.join(ASSETS, "maestra.html"), encoding="utf-8") as f:
        tpl = f.read()
    out = (tpl.replace("{{DECKS}}", json.dumps(decks)).replace("{{PALETAS}}", json.dumps(paletas))
           .replace("{{TITULO}}", a.titulo.replace("<", "&lt;").replace(">", "&gt;")))
    with open(a.salida, "w", encoding="utf-8") as f:
        f.write(out)
    print("OK %s (%d presentaciones, %d KB)" % (a.salida, len(decks), len(out) // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
