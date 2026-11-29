"""
Genera un vault de Obsidian a partir del grafo de Cortex (/api/graph).

Un .md por nodo, relaciones como [[wikilinks]], carpetas por tipo y tags por capa.
Ademas escribe .obsidian/graph.json con los grupos de color y las fuerzas ya tuneadas,
para que el graph view abra parecido a lo que ya vimos en Cortex.

    python make_vault.py [destino]      # destino por defecto: A:\\Agentes\\Cortex Vault

Las skills GLOBALES se escriben SIN aristas a los proyectos (son 2.589 links de
entropia cero: producian el asterisco). Quedan como notas huerfanas, que Obsidian
dibuja flotando alrededor -> exactamente el fondo esparcido que buscabamos.
Se muestran/ocultan con el toggle "Orphans" del graph view.
"""
import json, os, re, sys, urllib.request
from collections import defaultdict

API = os.environ.get("CORTEX_API", "http://localhost:8001/api/graph?project=ALL")
DEST = sys.argv[1] if len(sys.argv) > 1 else r"A:\Agentes\Cortex Vault"

CARPETA = {"project": "Proyectos", "module": "Modulos", "bug": "Bugs", "skill": "Skills"}
TAG = {"project": "proyecto", "module": "modulo", "bug": "bug", "skill": "skill",
       "generic": "submodulo", "flow": "flujo", "sf_field": "campo"}
JERARQUIA = {"contains_module", "has_submodule", "has_open_bug"}

_MALOS = re.compile(r'[\\/:*?"<>|#\[\]^]')


def slug(txt, limite=90):
    """Nombre de archivo valido en Windows y sin caracteres que rompan un wikilink."""
    t = _MALOS.sub("-", str(txt)).strip().strip(".")
    t = re.sub(r"\s+", " ", t)
    return (t[:limite].rstrip() or "sin-nombre")


def main():
    with urllib.request.urlopen(API, timeout=120) as r:
        g = json.load(r)
    nodes, links = g["nodes"], g["links"]
    ident = lambda v: v if isinstance(v, str) else v["id"]
    byid = {n["id"]: n for n in nodes}

    proyectos = {n["id"] for n in nodes if n.get("type") == "project"}

    # proyecto de pertenencia, siguiendo la jerarquia hacia arriba
    padre = {}
    for l in links:
        if l.get("relation") in JERARQUIA:
            padre.setdefault(ident(l["target"]), ident(l["source"]))

    def cluster(n):
        if n["id"] in proyectos:
            return n["id"]
        cur, hops = n["id"], 0
        while hops < 8:
            p = padre.get(cur)
            if not p:
                break
            if p in proyectos:
                return p
            cur, hops = p, hops + 1
        pr = n.get("project")
        return pr if pr in proyectos else None

    for n in nodes:
        n["_cl"] = cluster(n)
        n["_global"] = n.get("type") == "skill" and n["_cl"] is None

    # nombre de archivo unico por nodo (proyecto como prefijo para evitar colisiones)
    nombre, usados = {}, set()
    for n in nodes:
        base = slug(n.get("name") or n["id"])
        if n["id"] not in proyectos and n["_cl"]:
            base = f"{slug(n['_cl'], 30)} - {base}"   # el id del proyecto tambien se sanea: hay claves con '::'
        cand, k = base, 2
        while cand.lower() in usados:
            cand = f"{base} ({k})"; k += 1
        usados.add(cand.lower())
        nombre[n["id"]] = cand

    # aristas salientes, salteando las de las skills globales
    salidas = defaultdict(list)
    for l in links:
        s, t = ident(l["source"]), ident(l["target"])
        if s not in byid or t not in byid:
            continue
        if byid[s].get("_global") or byid[t].get("_global"):
            continue
        salidas[s].append((l.get("relation", "relates_to"), t))

    escritos = 0
    for n in nodes:
        tipo = n.get("type", "generic")
        carpeta = CARPETA.get(tipo, "Submodulos")
        if n["_global"]:
            carpeta = "Skills globales"
        d = os.path.join(DEST, carpeta)
        os.makedirs(d, exist_ok=True)

        tags = [TAG.get(tipo, "nodo")]
        if n["_global"]:
            tags.append("global")
        if n["_cl"]:
            tags.append(f"proyecto/{slug(n['_cl'], 40)}")

        cuerpo = ["---",
                  f"tipo: {tipo}",
                  f"proyecto: {n['_cl'] or 'GLOBAL'}",
                  "tags: [" + ", ".join(tags) + "]"]
        if n.get("failure_rate_pct") is not None:
            cuerpo.append(f"failure_rate_pct: {n['failure_rate_pct']}")
        cuerpo += ["---", "", f"# {n.get('name') or n['id']}", ""]

        porRel = defaultdict(list)
        for rel, t in salidas.get(n["id"], []):
            porRel[rel].append(t)
        for rel in sorted(porRel):
            cuerpo.append(f"## {rel}")
            for t in sorted(porRel[rel], key=lambda x: nombre[x].lower()):
                cuerpo.append(f"- [[{nombre[t]}]]")
            cuerpo.append("")

        with open(os.path.join(d, nombre[n["id"]] + ".md"), "w", encoding="utf-8") as f:
            f.write("\n".join(cuerpo))
        escritos += 1

    # ── configuracion del vault ───────────────────────────────────────────────
    cfg = os.path.join(DEST, ".obsidian")
    os.makedirs(cfg, exist_ok=True)

    grafo = {
        "collapse-filter": True, "search": "", "showTags": False,
        "showAttachments": False, "hideUnresolved": True, "showOrphans": True,
        "collapse-color-groups": False,
        "colorGroups": [
            {"query": "path:Bugs",            "color": {"a": 1, "rgb": 14446679}},   # #DC6B57
            {"query": "path:Submodulos",      "color": {"a": 1, "rgb": 8689318}},    # #8496A6
            {"query": "path:Modulos",         "color": {"a": 1, "rgb": 5814170}},    # #58B79A
            {"query": "path:Proyectos",       "color": {"a": 1, "rgb": 4629956}},    # #46A5C4
            {"query": "path:\"Skills globales\"", "color": {"a": 1, "rgb": 4079419}},
            {"query": "path:Skills",          "color": {"a": 1, "rgb": 14065212}},   # #D6A03C
        ],
        "collapse-display": False, "showArrow": False, "textFadeMultiplier": -0.6,
        "nodeSizeMultiplier": 0.85, "lineSizeMultiplier": 0.5,
        "collapse-forces": False,
        "centerStrength": 0.28, "repelStrength": 12, "linkStrength": 0.65,
        "linkDistance": 90, "scale": 0.35, "close": True,
    }
    with open(os.path.join(cfg, "graph.json"), "w", encoding="utf-8") as f:
        json.dump(grafo, f, indent=2)
    with open(os.path.join(cfg, "app.json"), "w", encoding="utf-8") as f:
        json.dump({"promptDelete": False, "alwaysUpdateLinks": True,
                   "attachmentFolderPath": "_adjuntos"}, f, indent=2)
    with open(os.path.join(cfg, "appearance.json"), "w", encoding="utf-8") as f:
        json.dump({"theme": "obsidian", "accentColor": "#46A5C4"}, f, indent=2)

    por_tipo = defaultdict(int)
    for n in nodes:
        por_tipo["global" if n["_global"] else n.get("type", "generic")] += 1
    print(f"vault: {DEST}")
    print(f"notas: {escritos}")
    print("por tipo: " + ", ".join(f"{k}={v}" for k, v in sorted(por_tipo.items())))
    print(f"wikilinks: {sum(len(v) for v in salidas.values())} (de {len(links)} aristas; "
          f"las de skills globales se omiten a proposito)")


if __name__ == "__main__":
    main()
