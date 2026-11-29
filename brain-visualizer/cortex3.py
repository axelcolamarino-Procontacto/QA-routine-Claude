"""Datos de la vista de tres niveles de Cortex (constelación, cerebro, trabajo), leídos en vivo de BigQuery."""
import os, re, time, threading, datetime as dt
from collections import defaultdict
from google.cloud import bigquery

PROJECT = os.environ.get("KNOWLEDGE_PROJECT", "procontacto-agents-knowledge")
K = f"`{PROJECT}.knowledge"
G = f"`{PROJECT}.grafo"
_c = None
_CACHE = {"ts": 0, "data": None}
TTL_S = 300

ALIAS = {"deploy": "devops", "qa_agent": "qa", "relevamiento": "analyst"}
AGENTS = ["analyst", "implementer", "qa", "devops", "auditor", "improver"]
SECRET = re.compile(r"(xox[abp]-[\w-]+|sk-[\w-]{10,}|force://\S+|eyJ[\w-]{20,}\.[\w-]+\.[\w-]+|[A-Za-z0-9_\-]{40,})")
ISSUE = re.compile(r"\b([A-Z][A-Z0-9]{1,9}-\d{1,5})\b")


def q(sql):
    global _c
    if _c is None:
        _c = bigquery.Client(project=PROJECT)
    return [dict(r) for r in _c.query(sql).result()]


def norm(a):
    a = (a or "").lower()
    return ALIAS.get(a, a)


COSTO = re.compile(r"(costo_usd|costo|usd)\s*[:=]?\s*\$?\s*\d+(\.\d+)?", re.I)
HDR = re.compile(r"^(LLAMADO|RESPUESTA)\s+v\d+.*?(---\s*|$)", re.S)


def clean(t, n=240):
    t = (t or "").strip()
    m = HDR.match(t)
    if m:
        head = t[:m.end()]
        t = t[m.end():] or re.sub(r"\b(id|charla|intercambio|cadena|hilo|transporte|costo_usd):\s*\S+", "", head)
        t = re.sub(r"^(LLAMADO|RESPUESTA)\s+v\d+\s*", "", t).strip()
    t = COSTO.sub("", t)
    t = SECRET.sub("[…]", t.replace("\n", " ").strip())
    return t[:n] + ("…" if len(t) > n else "")


def iso(x):
    return x.isoformat() if x else None


def build():
    NOW = dt.datetime.now(dt.timezone.utc)
    out = {"generado": NOW.isoformat(), "agentes": {}, "enlaces": [], "cerebro": {}, "trabajos": []}

    # ---------- nivel 1: conversaciones y actividad
    conv = q(f"""select from_agent a, to_agent b, kind, ts, message from {K}.agent_conversations`
                 where ts > timestamp_sub(current_timestamp(), interval 30 day)""")
    act = q(f"""select agente, ts, proyecto, issue, estado, resumen from {K}.actividad_agentes`
                where ts > timestamp_sub(current_timestamp(), interval 30 day)""")
    gas = q(f"""select fecha ts, agente, proyecto, issue, ejecucion, modelo_real, rachas_sin_avance, rachas_error_repetido,
                       relecturas, compactaciones, llamadas_sin_pedido, tokens_entrada, tokens_salida
                from {K}.gastos_agentes_registro` where fecha > timestamp_sub(current_timestamp(), interval 30 day)""")

    links = defaultdict(lambda: {"n7": 0, "n30": 0, "tipos": defaultdict(int)})
    ev = defaultdict(list)
    for r in conv:
        a, b = norm(r["a"]), norm(r["b"])
        if a in AGENTS:
            ev[a].append(r["ts"])
        if a in AGENTS and b in AGENTS and a != b:
            L = links[(a, b)]
            L["n30"] += 1
            L["tipos"][r["kind"]] += 1
            if r["ts"] > NOW - dt.timedelta(days=7):
                L["n7"] += 1
    for r in act:
        ev[norm(r["agente"])].append(r["ts"])
    for r in gas:
        ev[norm(r["agente"])].append(r["ts"])

    for (a, b), L in links.items():
        out["enlaces"].append({"de": a, "a": b, "n7": L["n7"], "n30": L["n30"],
                               "tipos": dict(sorted(L["tipos"].items(), key=lambda x: -x[1]))})

    for ag in AGENTS:
        ts = sorted(ev[ag])
        dias = [0] * 30
        for t in ts:
            d = (NOW - t).days
            if 0 <= d < 30:
                dias[29 - d] += 1
        ult = ts[-1] if ts else None
        out["agentes"][ag] = {
            "ultimo": iso(ult),
            "eventos7": sum(1 for t in ts if t > NOW - dt.timedelta(days=7)),
            "eventos30": len(ts),
            "dias": dias,
        }

    # ---------- nivel 2: cerebro por agente
    def heat(ultima, estado):
        if estado in ("retirada", "baja"):
            return "retirado"
        if not ultima:
            return "nunca"
        d = (NOW - ultima).days
        return "caliente" if d <= 7 else "tibio" if d <= 30 else "frio"


    apr = defaultdict(list)
    for r in q(f"""select agente, skill_id id, coalesce(title, cuando) titulo, coalesce(hacer, description) detalle, tipo, estado,
                          coalesce(use_count,0) usos, coalesce(utiles,0) utiles, coalesce(danina,0) danina,
                          coalesce(ultima_aplicacion, last_used) ultima, created_at creada, project proyecto
                   from {K}.agent_skills`"""):
        apr[norm(r["agente"]) or "qa"].append(r)
    IMPL = os.environ.get("IMPL_SKILLS_TABLA", "procontacto-agents-implementer.impl_agent")
    for r in q(f"""with uso as (
                     select skill_id, count(*) n, countif(evento='confirmada') conf, countif(evento='inyectada') iny, max(ts) ultima
                     from `{IMPL}.skills_por_run` group by 1)
                   select 'implementer' agente, s.skill_id id, coalesce(s.cuando, s.title) titulo,
                          coalesce(s.hacer, s.description) detalle, s.tipo,
                          if(not ifnull(s.active, false), 'retirada', coalesce(s.estado, case when s.verificacion in ('verificada','aprobada')
                             then 'activa' when s.verificacion = 'por_verificar' then 'propuesta' else 'retirada' end)) estado,
                          coalesce(u.n, 0) usos, coalesce(s.utiles, 0) utiles, coalesce(s.danina, 0) danina,
                          greatest(coalesce(u.ultima, timestamp '2000-01-01'), coalesce(s.ultima_aplicacion, timestamp '2000-01-01')) ultima_raw,
                          s.created_at creada, s.project proyecto, coalesce(u.conf,0) conf, coalesce(u.iny,0) iny
                   from `{IMPL}.agent_skills` s left join uso u using (skill_id)"""):
        r["ultima"] = None if r["ultima_raw"].year == 2000 else r["ultima_raw"]
        apr["implementer"].append(r)
    for r in q(f"""select 'devops' agente, id, coalesce(cuando, error) titulo, coalesce(hacer, arreglo) detalle, tipo, estado,
                          coalesce(usos,0) usos, coalesce(utiles,0) utiles, coalesce(danina,0) danina,
                          coalesce(aplicada, actualizada) ultima, creada, proyecto
                   from {K}.lecciones_devops`"""):
        apr["devops"].append(r)

    conoc = defaultdict(list)
    for r in q(f"""select agente, project proyecto, desde, relacion, hacia, registrado_at ts from {G}.relaciones`"""):
        conoc[norm(r["agente"])].append(r)
    for r in q(f"""select fuente agente, project proyecto, desde, relacion, hacia, registrado_at ts from {G}.t_triples`
                   where fuente in ('qa','implementer','devops','analyst')"""):
        conoc[norm(r["agente"])].append(r)

    acciones = defaultdict(lambda: defaultdict(lambda: {"n": 0, "n30": 0, "riesgo_alto": 0, "ultima": None}))
    for r in q(f"""select agent, action, risk, count(*) n,
                          countif(ts > timestamp_sub(current_timestamp(), interval 30 day)) n30, max(ts) ultima
                   from {K}.guard_events` group by 1,2,3"""):
        A = acciones[norm(r["agent"])][r["action"] or "?"]
        A["n"] += r["n"]; A["n30"] += r["n30"]
        if r["risk"] == "high":
            A["riesgo_alto"] += r["n"]
        if not A["ultima"] or r["ultima"] > A["ultima"]:
            A["ultima"] = r["ultima"]
    for r in q(f"""select agente, tipo action, count(*) n, countif(registrado_at > timestamp_sub(current_timestamp(), interval 30 day)) n30,
                          max(registrado_at) ultima from {G}.hechos` group by 1,2"""):
        A = acciones[norm(r["agente"])]["registra " + r["action"]]
        A["n"] += r["n"]; A["n30"] += r["n30"]; A["ultima"] = r["ultima"]

    for ag in AGENTS:
        L = apr.get(ag, [])
        nodos_a = [{
            "id": str(r["id"]), "t": clean(r["titulo"], 120), "d": clean(r["detalle"], 300), "tipo": r["tipo"] or "lección",
            "estado": r["estado"] or "sin estado", "usos": int(r["usos"] or 0), "utiles": int(r["utiles"] or 0),
            "danina": int(r["danina"] or 0), "ultima": iso(r["ultima"]),
            "conf": int(r.get("conf") or 0), "iny": int(r.get("iny") or 0), "p": r["proyecto"], "h": heat(r["ultima"], r["estado"]),
        } for r in L]
        nodos_a.sort(key=lambda x: (-x["usos"], x["t"]))
        porp = defaultdict(lambda: {"n": 0, "n30": 0, "rel": defaultdict(int), "ej": [], "ultima": None})
        for r in conoc.get(ag, []):
            P = porp[r["proyecto"] or "—"]
            P["n"] += 1
            P["rel"][r["relacion"]] += 1
            if r["ts"] and r["ts"] > NOW - dt.timedelta(days=30):
                P["n30"] += 1
            if r["ts"] and (not P["ultima"] or r["ts"] > P["ultima"]):
                P["ultima"] = r["ts"]
            if len(P["ej"]) < 6:
                P["ej"].append(clean(f'{r["desde"]} · {r["relacion"]} · {r["hacia"]}', 160))
        nodos_c = [{"p": p, "n": v["n"], "n30": v["n30"], "ultima": iso(v["ultima"]),
                    "h": heat(v["ultima"], None),
                    "rel": dict(sorted(v["rel"].items(), key=lambda x: -x[1])[:6]), "ej": v["ej"]}
                   for p, v in porp.items()]
        nodos_c.sort(key=lambda x: -x["n"])
        nodos_h = [{"t": k, "n": v["n"], "n30": v["n30"], "alto": v["riesgo_alto"], "ultima": iso(v["ultima"]),
                    "h": heat(v["ultima"], None)} for k, v in acciones.get(ag, {}).items()]
        nodos_h.sort(key=lambda x: -x["n"])
        estados = defaultdict(int)
        for r in act:
            if norm(r["agente"]) == ag:
                e = re.sub(r"\s+en\s.*$", "", r["estado"] or "")
                estados[e] += 1
        out["cerebro"][ag] = {"aprendizajes": nodos_a, "conocimiento": nodos_c, "acciones": nodos_h,
                              "trabajo": dict(sorted(estados.items(), key=lambda x: -x[1]))}

    # ---------- nivel 3: trabajos (issue) con línea de tiempo entre agentes
    por_issue = defaultdict(list)
    for r in act:
        if r["issue"]:
            por_issue[r["issue"]].append({"ts": r["ts"], "ag": norm(r["agente"]), "k": "estado",
                                          "t": clean(f'{r["estado"]} — {r["resumen"]}'), "p": r["proyecto"]})
    for r in conv:
        for iss in set(ISSUE.findall(r["message"] or "")):
            por_issue[iss].append({"ts": r["ts"], "ag": norm(r["a"]), "a": norm(r["b"]), "k": r["kind"],
                                   "t": clean(r["message"])})
    for r in gas:
        if r["issue"]:
            por_issue[r["issue"]].append({"ts": r["ts"], "ag": norm(r["agente"]), "k": "ejecución",
                                          "t": f'ejecución {r["ejecucion"] or ""} · {r["modelo_real"] or ""}',
                                          "m": {"sin_avance": r["rachas_sin_avance"], "error_repetido": r["rachas_error_repetido"],
                                                "relecturas": r["relecturas"], "compactaciones": r["compactaciones"],
                                                "llamadas_sin_pedido": r["llamadas_sin_pedido"]}})
    ver = defaultdict(list)
    for r in q(f"""select issue, env, veredicto, ok, total, falla, created_at ts from {K}.veredictos`
                   where created_at > timestamp_sub(current_timestamp(), interval 30 day)"""):
        ver[r["issue"]].append(r)
    for iss, rows in ver.items():
        for r in rows:
            por_issue[iss].append({"ts": r["ts"], "ag": "qa", "k": "veredicto",
                                   "t": f'{r["veredicto"]} en {r["env"]}: {r["ok"]}/{r["total"]} OK, {r["falla"]} fallan'})

    cands = []
    for iss, evs in por_issue.items():
        ags = {e["ag"] for e in evs if e["ag"] in AGENTS}
        if len(evs) < 3:
            continue
        evs.sort(key=lambda e: e["ts"])
        cands.append((len(ags), evs[-1]["ts"], iss, evs))
    cands.sort(key=lambda x: (-x[0], -x[1].timestamp()))
    for nag, last, iss, evs in cands[:60]:
        proy = next((e.get("p") for e in evs if e.get("p")), iss.split("-")[0])
        out["trabajos"].append({"issue": iss, "proyecto": proy, "agentes": sorted({e["ag"] for e in evs if e["ag"] in AGENTS}),
                                "inicio": iso(evs[0]["ts"]), "fin": iso(evs[-1]["ts"]),
                                "eventos": [{**{k: v for k, v in e.items() if k not in ("ts", "p")}, "ts": iso(e["ts"])}
                                            for e in evs[-80:]]})

    return out


_LOCK = threading.Lock()


def _refresh():
    if not _LOCK.acquire(blocking=False):
        return
    try:
        _CACHE["data"] = build()
        _CACHE["ts"] = time.time()
    finally:
        _LOCK.release()


def get():
    """Devuelve la última foto; si venció, la renueva en segundo plano sin hacer esperar."""
    if _CACHE["data"] is None:
        with _LOCK:
            if _CACHE["data"] is None:
                _CACHE["data"] = build()
                _CACHE["ts"] = time.time()
    elif time.time() - _CACHE["ts"] > TTL_S:
        threading.Thread(target=_refresh, daemon=True).start()
    return _CACHE["data"]


def warm():
    threading.Thread(target=_refresh, daemon=True).start()
