"""Actualiza el canvas de Cortex en Slack: saca la imagen del grafo y la deja en un canvas del DM.

Variables: CORTEX_SLACK_SECRET (secreto con el token del bot), CORTEX_SLACK_EMAIL (a quién va el DM),
CORTEX_URL (servidor de Cortex; si falta, levanta uno local en el puerto 8099).
"""
import json, os, subprocess, sys, time, urllib.parse, urllib.request

PROYECTO = os.environ.get("KNOWLEDGE_PROJECT", "procontacto-agents-knowledge")
URL_PUBLICA = "https://cortex-119775173410.us-central1.run.app/"


def token() -> str:
    if os.environ.get("SLACK_BOT_TOKEN"):
        return os.environ["SLACK_BOT_TOKEN"].strip()
    from google.cloud import secretmanager
    c = secretmanager.SecretManagerServiceClient()
    n = f"projects/{PROYECTO}/secrets/{os.environ.get('CORTEX_SLACK_SECRET', 'CORTEX_SLACK_BOT_TOKEN_QA')}/versions/latest"
    return c.access_secret_version(name=n).payload.data.decode().strip()


TOK = None


def api(metodo, datos=None, form=False):
    if form:
        cuerpo, ct = urllib.parse.urlencode(datos or {}).encode(), "application/x-www-form-urlencoded"
    else:
        cuerpo, ct = json.dumps(datos or {}).encode(), "application/json; charset=utf-8"
    r = urllib.request.Request("https://slack.com/api/" + metodo, data=cuerpo,
                               headers={"Authorization": "Bearer " + TOK, "Content-Type": ct})
    d = json.load(urllib.request.urlopen(r, timeout=60))
    if not d.get("ok"):
        raise RuntimeError(f"{metodo}: {d.get('error')} {d.get('response_metadata', '')}")
    return d


GRAFOS = ["qa", "implementer"]


def capturar(salidas: dict) -> None:
    url = os.environ.get("CORTEX_URL")
    srv = None
    if not url:
        url = "http://127.0.0.1:8099"
        srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "server:app", "--port", "8099"],
                               cwd=os.path.dirname(os.path.abspath(__file__)))
        for _ in range(60):
            try:
                urllib.request.urlopen(url + "/api/graph?agent=qa", timeout=60)
                break
            except Exception:
                time.sleep(2)
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(args=["--no-sandbox"])
            for agente, salida in salidas.items():
                ctx = b.new_context(viewport={"width": 1600, "height": 1000}, device_scale_factor=2)
                ctx.add_init_script(f"try{{localStorage.setItem('cortexGraphAgent','{agente}')}}catch(e){{}}")
                pg = ctx.new_page()
                pg.goto(url + "/", timeout=120_000)
                pg.wait_for_function("document.getElementById('loading') && getComputedStyle(document.getElementById('loading')).display==='none'",
                                     timeout=120_000)
                pg.wait_for_timeout(22_000)
                pg.screenshot(path=salida)
                ctx.close()
            b.close()
    finally:
        if srv:
            srv.terminate()


def subir(png: str, nombre: str = "cortex.png") -> dict:
    tam = os.path.getsize(png)
    up = api("files.getUploadURLExternal", {"filename": nombre, "length": tam}, form=True)
    with open(png, "rb") as f:
        urllib.request.urlopen(urllib.request.Request(up["upload_url"], data=f.read(), method="POST"), timeout=120)
    fin = api("files.completeUploadExternal", {"files": [{"id": up["file_id"], "title": "Cortex"}]})
    return fin["files"][0]


def contenido(permalink: str, cifras: str) -> str:
    hora = time.strftime("%d/%m %H:%M", time.localtime())
    return (f"![]({permalink})\n\n[Abrir Cortex interactivo]({URL_PUBLICA})\n\n"
            f"## Cómo se lee\n\n- Cada racimo es un proyecto; los puntos son módulos, casos y bugs que el agente conoce.\n"
            f"- Rojo: bugs abiertos. Verde: módulos. Gris: submódulos.\n\n"
            f"## Ahora\n\n{cifras}\n\n::: {{.callout}}\nSe actualiza solo cada hora. Última actualización: {hora}.\n:::")


def cifras() -> str:
    try:
        url = os.environ.get("CORTEX_URL") or "http://127.0.0.1:8099"
        g = json.load(urllib.request.urlopen(url + "/api/graph?agent=qa", timeout=60))
        tipos = {}
        for n in g.get("nodes", []):
            tipos[n.get("type")] = tipos.get(n.get("type"), 0) + 1
        return (f"- **{tipos.get('project', 0)}** proyectos, **{tipos.get('module', 0)}** módulos y "
                f"**{tipos.get('bug', 0)}** bugs en el cerebro del QA.")
    except Exception:
        return "- Cifras no disponibles en esta actualización."


def resumen_agentes() -> dict:
    """Cifras por agente para la pestaña Inicio (las mismas que la vista /red)."""
    import cortex3
    d = cortex3.build()
    out = {}
    for ag, A in d["agentes"].items():
        B = d["cerebro"].get(ag, {})
        ap = B.get("aprendizajes", [])
        cuenta = {}
        for x in ap:
            cuenta[x["h"]] = cuenta.get(x["h"], 0) + 1
        pases = sorted([e for e in d["enlaces"] if e["de"] == ag or e["a"] == ag], key=lambda e: -e["n7"])[:4]
        out[ag] = {
            "eventos7": A["eventos7"], "ultimo": A["ultimo"],
            "aprendizajes": {"total": len(ap), "usados30": cuenta.get("caliente", 0) + cuenta.get("tibio", 0),
                             "usados7": cuenta.get("caliente", 0), "nunca": cuenta.get("nunca", 0)},
            "proyectos": [[c["p"], c["n"]] for c in B.get("conocimiento", [])[:5]],
            "pases": [[("→ " + e["a"]) if e["de"] == ag else ("← " + e["de"]), e["n7"]] for e in pases],
            "trabajo": list(B.get("trabajo", {}).items())[:4],
        }
    return out


def guardar_estado(estado: dict) -> None:
    bucket = os.environ.get("CORTEX_BUCKET")
    if not bucket:
        return
    from google.cloud import storage
    storage.Client(project=PROYECTO).bucket(bucket).blob("slack/estado.json").upload_from_string(
        json.dumps(estado, ensure_ascii=False), content_type="application/json")


def main():
    global TOK
    TOK = token()
    email = os.environ.get("CORTEX_SLACK_EMAIL", "axel.colamarino@procontacto.com.mx")
    uid = api("users.lookupByEmail", {"email": email}, form=True)["user"]["id"]
    canal = api("conversations.open", {"users": uid})["channel"]["id"]
    tmp = os.environ.get("TMPDIR", "/tmp")
    pngs = {a: os.path.join(tmp, f"cortex-{a}.png") for a in GRAFOS}
    capturar(pngs)
    if os.environ.get("CORTEX_BUCKET"):
        from google.cloud import storage
        bk = storage.Client(project=PROYECTO).bucket(os.environ["CORTEX_BUCKET"])
        for a, p in pngs.items():
            bk.blob(f"slack/cortex-{a}.png").upload_from_filename(p, content_type="image/png")
    resumen = cifras()
    subidos = {a: subir(p, f"cortex-{a}.png") for a, p in pngs.items()}
    canvas = os.environ.get("CORTEX_CANVAS_ID", "").strip()
    md = contenido(subidos["qa"]["permalink"], resumen)
    if canvas:
        api("canvases.edit", {"canvas_id": canvas, "changes": [{"operation": "replace",
                                                                "document_content": {"type": "markdown", "markdown": md}}]})
    else:
        canvas = api("conversations.canvases.create", {"channel_id": canal,
                                                        "document_content": {"type": "markdown", "markdown": md}})["canvas_id"]
    try:
        agentes = resumen_agentes()
    except Exception as e:
        print(json.dumps({"aviso": "sin cifras por agente", "error": str(e)[:200]}))
        agentes = {}
    for a, f in subidos.items():
        agentes.setdefault(a, {})["imagen"] = f["id"]
    guardar_estado({"generado": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "agentes": agentes})
    nuevos = {f["id"] for f in subidos.values()}
    yo = api("auth.test")["user_id"]
    viejos = api("files.list", {"user": yo, "types": "images", "count": 100}, form=True).get("files", [])
    for v in viejos:
        if v["id"] not in nuevos and str(v.get("name", "")).startswith("cortex"):
            try:
                api("files.delete", {"file": v["id"]}, form=True)
            except Exception:
                pass
    print(json.dumps({"ok": True, "canal": canal, "canvas": canvas, "imagenes": sorted(nuevos)}))


if __name__ == "__main__":
    main()
