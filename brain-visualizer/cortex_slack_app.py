"""Pestaña Inicio de Cortex en Slack: un tablero por agente que se navega con botones.

Servicio público (Slack tiene que llegar): verifica la firma de cada pedido. Lee las cifras y las
imágenes que deja el job cortex-slack en GCS (slack/estado.json).
"""
import hashlib, hmac, json, os, time, urllib.parse, urllib.request
from datetime import datetime, timezone

from pathlib import Path

from fastapi import BackgroundTasks, FastAPI, Request, Response
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse

PROYECTO = os.environ.get("KNOWLEDGE_PROJECT", "procontacto-agents-knowledge")
BUCKET = os.environ.get("CORTEX_BUCKET", "")
URL_CORTEX = "https://cortex-119775173410.us-central1.run.app/"
URL_PROPIA = os.environ.get("CORTEX_APP_URL", "https://cortex-slack-app-zcisxfa3qq-uc.a.run.app").rstrip("/")
DIAS_LINK = 7
AQUI = Path(__file__).parent
NOMBRES = {"qa": "QA", "implementer": "Implementer", "devops": "DevOps", "analyst": "Analyst",
           "auditor": "Auditor", "improver": "Improver"}
app = FastAPI(title="Cortex Slack")
_sec, _estado = {}, {"ts": 0, "d": {}}


def secreto(nombre: str) -> str:
    if nombre not in _sec:
        from google.cloud import secretmanager
        c = secretmanager.SecretManagerServiceClient()
        _sec[nombre] = c.access_secret_version(
            name=f"projects/{PROYECTO}/secrets/{nombre}/versions/latest").payload.data.decode().strip()
    return _sec[nombre]


def firma_ok(req_body: bytes, ts: str, firma: str) -> bool:
    try:
        clave = secreto(os.environ.get("CORTEX_SLACK_SIGNING_SECRET", "CORTEX_SLACK_SIGNING_SECRET_QA"))
    except Exception:
        return False
    if not ts or abs(time.time() - int(ts)) > 300:
        return False
    base = b"v0:" + ts.encode() + b":" + req_body
    esperado = "v0=" + hmac.new(clave.encode(), base, hashlib.sha256).hexdigest()
    return hmac.compare_digest(esperado, firma or "")


def firmar(agente: str, vence: int) -> str:
    clave = secreto(os.environ.get("CORTEX_SLACK_SIGNING_SECRET", "CORTEX_SLACK_SIGNING_SECRET_QA"))
    return hmac.new(clave.encode(), f"embed:{agente}:{vence}".encode(), hashlib.sha256).hexdigest()[:32]


def pase(agente: str) -> str:
    vence = int(time.time()) + DIAS_LINK * 86400
    return f"{vence}.{firmar(agente, vence)}"


def pase_ok(agente: str, t: str) -> bool:
    try:
        vence, firma = t.split(".", 1)
        return int(vence) > time.time() and hmac.compare_digest(firma, firmar(agente, int(vence)))
    except Exception:
        return False


def gcs_bytes(ruta: str) -> bytes:
    from google.cloud import storage
    return storage.Client(project=PROYECTO).bucket(BUCKET).blob(ruta).download_as_bytes()


def estado() -> dict:
    if time.time() - _estado["ts"] > 60 and BUCKET:
        try:
            from google.cloud import storage
            txt = storage.Client(project=PROYECTO).bucket(BUCKET).blob("slack/estado.json").download_as_text()
            _estado["d"], _estado["ts"] = json.loads(txt), time.time()
        except Exception as e:
            print(json.dumps({"aviso": "sin estado", "error": str(e)[:200]}))
    return _estado["d"]


def slack(metodo: str, datos: dict) -> dict:
    tok = secreto(os.environ.get("CORTEX_SLACK_SECRET", "CORTEX_SLACK_BOT_TOKEN_QA"))
    r = urllib.request.Request("https://slack.com/api/" + metodo, data=json.dumps(datos).encode(),
                               headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json; charset=utf-8"})
    d = json.load(urllib.request.urlopen(r, timeout=20))
    if not d.get("ok"):
        print(json.dumps({"slack": metodo, "error": d.get("error"), "detalle": d.get("response_metadata")}))
    return d


def hace(iso: str) -> str:
    if not iso:
        return "sin registro"
    try:
        t = datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
    except ValueError:
        return "sin registro"
    h = (datetime.now(timezone.utc) - t).total_seconds() / 3600
    return f"hace {max(1, round(h * 60))} min" if h < 1 else f"hace {round(h)} h" if h < 48 else f"hace {round(h / 24)} días"


def lista(filas, vacio="Sin datos.") -> str:
    return "\n".join(f"• {a}  *{b}*" for a, b in filas) if filas else vacio


def vista(agente: str) -> dict:
    E = estado()
    A = (E.get("agentes") or {}).get(agente, {})
    nombre = NOMBRES.get(agente, agente)
    botones = [{"type": "button", "text": {"type": "plain_text", "text": n}, "action_id": f"ver:{a}", "value": a,
                **({"style": "primary"} if a == agente else {})} for a, n in NOMBRES.items()]
    b = [
        {"type": "header", "text": {"type": "plain_text", "text": "Cortex · cerebro de los agentes"}},
        {"type": "context", "elements": [{"type": "mrkdwn", "text":
            f"Actualizado {hace(E.get('generado'))} · se renueva cada hora · elegí un agente"}]},
        {"type": "actions", "elements": botones},
        {"type": "divider"},
        {"type": "section", "text": {"type": "mrkdwn", "text":
            f"*{nombre}*  ·  {A.get('eventos7', 0)} eventos en 7 días · último {hace(A.get('ultimo'))}"}},
    ]
    if A.get("imagen"):
        b.append({"type": "image", "slack_file": {"id": A["imagen"]}, "alt_text": f"Grafo de conocimiento de {nombre}"})
    ap = A.get("aprendizajes") or {}
    if ap.get("total"):
        b.append({"type": "section", "fields": [
            {"type": "mrkdwn", "text": f"*Aprendizajes*\n{ap['total']}"},
            {"type": "mrkdwn", "text": f"*Usados en 30 días*\n{ap.get('usados30', 0)}"},
            {"type": "mrkdwn", "text": f"*Usados en 7 días*\n{ap.get('usados7', 0)}"},
            {"type": "mrkdwn", "text": f"*Nunca usados*\n{ap.get('nunca', 0)}"}]})
    else:
        b.append({"type": "context", "elements": [{"type": "mrkdwn", "text":
            f"{nombre} todavía no guarda aprendizajes en BigQuery."}]})
    nom = lambda t: " ".join(NOMBRES.get(p, p) for p in str(t).split(" "))
    b += [
        {"type": "section", "text": {"type": "mrkdwn", "text": "*Lo que más conoce*\n" + lista(A.get("proyectos"))}},
        {"type": "section", "text": {"type": "mrkdwn", "text": "*Con quién trabajó (7 días)*\n" +
                                     lista([[nom(t), n] for t, n in A.get("pases") or []])}},
        {"type": "section", "text": {"type": "mrkdwn", "text": "*Qué estuvo haciendo (30 días)*\n" + lista(A.get("trabajo"))}},
        {"type": "actions", "elements": [{"type": "button", "text": {"type": "plain_text", "text": "Abrir Cortex interactivo"},
                                          "url": URL_CORTEX, "action_id": "abrir"}]},
    ]
    return {"type": "home", "blocks": b}


def publicar(usuario: str, agente: str) -> None:
    slack("views.publish", {"user_id": usuario, "view": vista(agente)})


@app.post("/slack/events")
async def eventos(req: Request, bg: BackgroundTasks):
    cuerpo = await req.body()
    d = json.loads(cuerpo or b"{}")
    if d.get("type") == "url_verification":
        return {"challenge": d.get("challenge")}
    if not firma_ok(cuerpo, req.headers.get("x-slack-request-timestamp"), req.headers.get("x-slack-signature")):
        return Response(status_code=401)
    if req.headers.get("x-slack-retry-num"):
        return Response(status_code=200)
    ev = d.get("event") or {}
    if ev.get("type") == "link_shared":
        bg.add_task(desplegar, ev)
    if ev.get("type") == "app_home_opened" and ev.get("tab") == "home":
        bg.add_task(publicar, ev["user"], "qa")
    if ev.get("type") in ("message", "app_mention") and not ev.get("bot_id") and not ev.get("subtype"):
        if ev.get("type") == "app_mention" or ev.get("channel_type") == "im":
            bg.add_task(responder_como_agente, ev)
    return Response(status_code=200)


def responder_como_agente(ev: dict) -> None:
    """Prueba del modo agente: hace lo mismo que los agentes de ProContacto (estado con loading_messages
    por el método viejo, respuesta en hilo y estado vacío al cerrar) para ver cómo lo pinta Slack."""
    canal, hilo = ev.get("channel"), ev.get("thread_ts") or ev.get("ts")
    slack("assistant.threads.setStatus", {"channel_id": canal, "thread_ts": hilo, "status": "pensando",
                                          "loading_messages": ["leyendo tu pedido…", "buscando en el grafo…"]})
    time.sleep(4)
    E = estado().get("agentes") or {}
    filas = [f"• {NOMBRES.get(a, a)}: {v.get('eventos7', 0)} eventos en 7 días" for a, v in E.items()]
    slack("chat.postMessage", {"channel": canal, "thread_ts": hilo,
                               "text": "Recibí: _" + (ev.get("text") or "")[:200] + "_\n\n" + "\n".join(filas)})
    slack("assistant.threads.setStatus", {"channel_id": canal, "thread_ts": hilo, "status": ""})


def agente_del_link(url: str) -> str:
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    a = (q.get("agent") or q.get("agente") or ["qa"])[0].lower()
    return a if a in ("qa", "implementer") else "qa"


def tarjeta(url: str) -> dict:
    agente = agente_del_link(url)
    A = (estado().get("agentes") or {}).get(agente, {})
    nombre = NOMBRES.get(agente, agente)
    ap = A.get("aprendizajes") or {}
    linea = f"*Cortex · {nombre}*  ·  {A.get('eventos7', 0)} eventos en 7 días · último {hace(A.get('ultimo'))}"
    if ap.get("total"):
        linea += "\n" + f"{ap['total']} aprendizajes · {ap.get('usados7', 0)} usados esta semana"
    b = [{"type": "section", "text": {"type": "mrkdwn", "text": linea}}]
    if A.get("imagen"):
        b.append({"type": "image", "slack_file": {"id": A["imagen"]}, "alt_text": f"Grafo de {nombre}"})
    b.append({"type": "video", "title": {"type": "plain_text", "text": f"Explorar el grafo de {nombre}"},
              "title_url": url, "provider_name": "Cortex", "alt_text": f"Grafo interactivo de {nombre}",
              "video_url": f"{URL_PROPIA}/embed?agent={agente}&t={pase(agente)}",
              "thumbnail_url": f"{URL_PROPIA}/miniatura/{agente}.png"})
    return {"blocks": b}


def desplegar(ev: dict) -> None:
    unf = {l["url"]: tarjeta(l["url"]) for l in ev.get("links") or [] if "cortex" in l.get("domain", "")}
    if unf:
        slack("chat.unfurl", {"channel": ev["channel"], "ts": ev["message_ts"], "unfurls": unf})


@app.get("/embed", response_class=HTMLResponse)
def embed(agent: str = "qa", t: str = ""):
    if not pase_ok(agent, t):
        return HTMLResponse("<p style='font-family:sans-serif'>El link venció. Volvé a pegar el link de Cortex en Slack.</p>",
                            status_code=403)
    html = (AQUI / "estilos.html").read_text(encoding="utf-8")
    parche = ("<script>(function(){var T=%s,A=%s,f=window.fetch;window.fetch=function(u,o){"
              "if(typeof u==='string'&&u.indexOf('/api/graph')===0)u='/embed/graph?agent='+A+'&t='+encodeURIComponent(T);"
              "return f.call(this,u,o)}})()</script>") % (json.dumps(t), json.dumps(agent))
    return HTMLResponse(html.replace("<head>", "<head>" + parche, 1))


@app.get("/embed/graph")
def embed_grafo(agent: str = "qa", t: str = ""):
    if not pase_ok(agent, t):
        return JSONResponse({"error": "link vencido"}, status_code=403)
    return Response(gcs_bytes(f"cache/graph-{agent}-ALL.json"), media_type="application/json",
                    headers={"Cache-Control": "private, max-age=300"})


@app.get("/cortex-sim.js")
def sim():
    return FileResponse(AQUI / "cortex-sim.js", media_type="application/javascript")


@app.get("/miniatura/{agente}.png")
def miniatura(agente: str):
    if agente not in ("qa", "implementer"):
        return Response(status_code=404)
    return Response(gcs_bytes(f"slack/cortex-{agente}.png"), media_type="image/png",
                    headers={"Cache-Control": "public, max-age=3600"})


@app.post("/slack/interactions")
async def interacciones(req: Request, bg: BackgroundTasks):
    cuerpo = await req.body()
    if not firma_ok(cuerpo, req.headers.get("x-slack-request-timestamp"), req.headers.get("x-slack-signature")):
        return Response(status_code=401)
    p = json.loads(urllib.parse.parse_qs(cuerpo.decode()).get("payload", ["{}"])[0])
    for a in p.get("actions") or []:
        if str(a.get("action_id", "")).startswith("ver:"):
            bg.add_task(publicar, p["user"]["id"], a.get("value") or "qa")
    return Response(status_code=200)


@app.get("/salud")
def salud():
    return {"ok": True}
