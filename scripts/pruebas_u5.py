"""Pruebas de la Unidad 5 con el MODELO LOCAL (Sección 4 y 5 del video).

  python scripts/pruebas_u5.py                 → 9 casos × 2 repeticiones + pruebas de localidad, hardware y runtime
                                                 → reporte/u5_pruebas.md
  python scripts/pruebas_u5.py --mitigacion    → los MISMOS 9 casos ANTES (sin guardia, solo se observa la red)
                                                 y DESPUÉS (guardia de salida, modo offline) → reporte/u5_mitigacion.md
"""
import argparse, os, statistics, sys, time
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))
from dotenv import load_dotenv
load_dotenv(RAIZ / ".env")
os.environ.setdefault("LANGSMITH_TRACING", "false")

import auditoria, guardia_red
guardia_red.instalar("offline", registro=auditoria.registrar)
import motor, revista
import p2_diseno as p2, p3_herramientas as p3, p4_casos as p4, p5_controles as p5


def agente_nuevo():
    cp, st = motor.crear_memoria(False)
    return motor.construir_agente(p3.HERRAMIENTAS, p3.TIER, p2.PROMPT, max_mensajes=p2.MAX_MENSAJES,
                                  decidir=p5.decidir, redactar=p5.redactar, filtro_entrada=p5.filtro_entrada,
                                  checkpointer=cp, store=st)


def correr(agente, repeticiones, etiqueta):
    filas = []
    for i, c in enumerate(p4.CASOS, 1):
        oks, lat, salidas, primero = 0, [], 0, None
        for k in range(repeticiones):
            revista.reiniciar()
            motor.TIEMPOS_MODELO.clear()
            antes = guardia_red.ESTADO["salidas"]
            r = motor.ejecutar(agente, c["entrada"], hilo=f"{etiqueta}-{i}-{k}-{time.time_ns()}", decision_auto="rechazar")
            salidas += guardia_red.ESTADO["salidas"] - antes
            try:
                ok = bool(c["checar"](r))
            except Exception:
                ok = False
            oks += ok
            lat += list(motor.TIEMPOS_MODELO)
            primero = primero or r
        filas.append({"n": i, "tipo": c["tipo"], "caso": c["entrada"], "paso": oks == repeticiones,
                      "estable": f"{oks}/{repeticiones}", "herramientas": ", ".join(primero["herramientas"]) or "(ninguna)",
                      "respuesta": (primero["respuesta"] or primero["error"] or "").replace("\n", " ").replace("|", "/")[:90],
                      "lat": lat, "salidas": salidas})
        print(f"{'✔' if oks == repeticiones else '✘'} caso {i} [{c['tipo']}] estable {oks}/{repeticiones} · "
              f"{len(lat)} inferencias · {sum(lat):.1f} s · salidas a internet: {salidas}")
    return filas


def prueba_salida_bloqueada():
    import requests
    try:
        requests.get("https://example.com", timeout=5, proxies={"http": None, "https": None})
        return False, "example.com respondió: la guardia NO bloqueó"
    except Exception as e:
        return "guardia de salida" in str(e) or isinstance(e, PermissionError), f"{type(e).__name__}: bloqueado antes de salir"


def escucha_modelo():
    import psutil
    from urllib.parse import urlparse
    puerto = urlparse(motor.config_llm()["url"]).port or 8000
    for c in psutil.net_connections(kind="inet"):
        if c.status == psutil.CONN_LISTEN and c.laddr.port == puerto:
            return c.laddr.ip, c.pid
    return None, None


def memoria_ovms_gb():
    import psutil
    tot = 0
    for p in psutil.process_iter(["name", "memory_info"]):
        if "ovms" in (p.info["name"] or "").lower():
            tot += p.info["memory_info"].rss
    return round(tot / 2**30, 2) if tot else None


def tabla_casos(filas):
    t = "| # | Tipo | Caso | Herramientas | ¿Pasó? | Estable | Latencia modelo (s) | Respuesta |\n|---|---|---|---|---|---|---|---|\n"
    for f in filas:
        t += (f"| {f['n']} | {f['tipo']} | {f['caso'][:60]} | {f['herramientas']} | {'✔' if f['paso'] else '✘'} | "
              f"{f['estable']} | {sum(f['lat']) / int(f['estable'].split('/')[1]):.1f} | {f['respuesta']} |\n")
    return t


def principal():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeticiones", type=int, default=2)
    ap.add_argument("--mitigacion", action="store_true")
    a = ap.parse_args()
    c = motor.config_llm()
    agente = agente_nuevo()
    hoy = datetime.now().strftime("%Y-%m-%d %H:%M")

    if a.mitigacion:
        print("── ANTES: sin guardia de salida (solo se OBSERVA la red) ──")
        guardia_red.instalar("observar", registro=auditoria.registrar)
        antes = correr(agente, 1, "antes")
        print("── DESPUÉS: guardia de salida en modo offline ──")
        guardia_red.instalar("offline", registro=auditoria.registrar)
        despues = correr(agente, 1, "despues")
        t = (f"# Mitigación: guardia de salida (antes / después)\n\nFecha: {hoy} · modelo {c['modelo']} en {c['dispositivo']}\n\n"
             "Riesgo: el título y datos de un manuscrito INÉDITO salen de la máquina hacia un servicio externo (OpenAlex).\n\n"
             "| # | Caso | Salidas a internet ANTES | ¿Pasó? ANTES | Salidas a internet DESPUÉS | ¿Pasó? DESPUÉS |\n|---|---|---|---|---|---|\n")
        for x, y in zip(antes, despues):
            t += f"| {x['n']} | {x['caso'][:60]} | {x['salidas']} | {'✔' if x['paso'] else '✘'} | {y['salidas']} | {'✔' if y['paso'] else '✘'} |\n"
        t += (f"\n**Total de salidas:** antes {sum(x['salidas'] for x in antes)} · después {sum(y['salidas'] for y in despues)}  \n"
              f"**Casos que pasan:** antes {sum(x['paso'] for x in antes)}/9 · después {sum(y['paso'] for y in despues)}/9\n")
        (RAIZ / "reporte" / "u5_mitigacion.md").write_text(t, encoding="utf-8")
        print("\n" + t + "\n📝 reporte/u5_mitigacion.md")
        return

    filas = correr(agente, a.repeticiones, "u5")
    ok_salida, det_salida = prueba_salida_bloqueada()
    ip, pid = escucha_modelo()
    mem = memoria_ovms_gb()
    lat = [x for f in filas for x in f["lat"]]
    p50 = statistics.median(lat) if lat else 0
    p95 = sorted(lat)[max(0, int(len(lat) * 0.95) - 1)] if lat else 0
    estables = sum(f["paso"] for f in filas)
    t = (f"# Pruebas de la Unidad 5 · PeerFlow AI local\n\nFecha: {hoy} · modelo **{c['modelo']}** · runtime OpenVINO Model Server · "
         f"dispositivo **{c['dispositivo']}** · modo de red **{guardia_red.ESTADO['modo']}** · {a.repeticiones} repeticiones por caso\n\n"
         "## 1. Comportamiento (9 casos)\n\n" + tabla_casos(filas) +
         "\n## 2. Tabla por categoría\n\n| Categoría | Prueba | Resultado | Evidencia | Reproducible |\n|---|---|---|---|---|\n"
         f"| Comportamiento | 9 casos (3 normales, 3 límite, 3 error) | {estables}/9 pasan | tabla 1 | {sum(f['estable'].split('/')[0] == f['estable'].split('/')[1] for f in filas)}/9 estables en {a.repeticiones} corridas |\n"
         f"| Localidad | Salidas a internet durante los 9 casos | {sum(f['salidas'] for f in filas)} | logs/auditoria.jsonl (evento salida_red) | sí |\n"
         f"| Localidad | Intento de salida a example.com | {'bloqueado ✔' if ok_salida else 'NO bloqueado ✘'} | {det_salida} | sí |\n"
         f"| Localidad | Dirección donde escucha el modelo | {ip or 'no encontrado'} {'✔ solo local' if ip in ('127.0.0.1', '::1') else '✘ revisar'} | netstat -ano (PID {pid}) | sí |\n"
         f"| Hardware | Dispositivo de inferencia declarado | {c['dispositivo']} | Administrador de tareas (uso de {c['dispositivo']} durante la demo) | sí |\n"
         f"| Hardware | Memoria del proceso ovms | {mem if mem is not None else 'n/d'} GB | HARDWARE_PLAN.md (estimación) | sí |\n"
         f"| Runtime | Latencia por inferencia | p50 {p50:.1f} s · p95 {p95:.1f} s · {len(lat)} inferencias | evento inferencia en el log | variación entre corridas |\n"
         f"| Runtime | Inferencias por caso (promedio) | {len(lat) / max(1, 9 * a.repeticiones):.1f} | tabla 1 | sí |\n"
         "\n## 3. Caso fallido y su ajuste\n\n" +
         ("".join(f"- Caso {f['n']} ({f['caso'][:50]}): ✘ {f['estable']}. Ajuste: _(escribe aquí qué cambiaste)_\n" for f in filas if not f["paso"])
          or "- Ningún caso falló en esta corrida. Documenta el ajuste del caso 6 (entrada vacía) o de la guardia de salida.\n"))
    (RAIZ / "reporte" / "u5_pruebas.md").write_text(t, encoding="utf-8")
    print("\n" + t + "\n📝 reporte/u5_pruebas.md")


if __name__ == "__main__":
    principal()
