"""Arranque de PeerFlow AI LOCAL (Unidad 5):  python src/main.py

1) instala la guardia de salida  2) comprueba que OVMS responde en 127.0.0.1  3) abre la conversación.
"""
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from dotenv import load_dotenv
load_dotenv(AQUI.parent / ".env")
os.environ.setdefault("LANGSMITH_TRACING", "false")          # política bloqueada: sin trazas en la nube

import auditoria, guardia_red
estado = guardia_red.instalar(os.environ.get("MODO_RED"), registro=auditoria.registrar)   # ANTES de importar LangChain

import motor
c = motor.config_llm()
if c["backend"] == "ovms":
    try:
        t0 = time.perf_counter()
        with urllib.request.urlopen(c["url"].rstrip("/") + "/models", timeout=5) as r:
            modelos = [m["id"] for m in json.load(r).get("data", [])]
    except Exception as e:
        sys.exit(f"No responde OpenVINO Model Server en {c['url']} ({type(e).__name__}).\n"
                 "Arráncalo primero (README, paso 3) y vuelve a intentar.")
    if c["modelo"] not in modelos:
        sys.exit(f"OVMS responde pero no sirve {c['modelo']}. Modelos servidos: {modelos}")

import p2_diseno as p2, p3_herramientas as p3, p5_controles as p5

auditoria.registrar({"evento": "arranque", **c, "modo_red": estado["modo"],
                     "dominios_permitidos": sorted(estado["permitidos"]), "herramientas": [h.name for h in p3.HERRAMIENTAS]})
print("═" * 78)
print(" PeerFlow AI · revisión editorial inicial · VERSIÓN LOCAL (Unidad 5)")
print(f" Modelo: {c['modelo']}  ·  runtime: OpenVINO Model Server  ·  dispositivo: {c['dispositivo']}")
print(f" Servidor del modelo: {c['url']}  ·  modo de red: {estado['modo']}  ·  "
      f"dominios permitidos: {', '.join(sorted(estado['permitidos'])) or 'ninguno'}")
print(f" Log de auditoría: {auditoria.RUTA}")
print("═" * 78)

checkpointer, store = motor.crear_memoria(p2.PERSISTENTE, ruta=str(AQUI.parent / "memoria_agente.db"))
agente = motor.construir_agente(p3.HERRAMIENTAS, p3.TIER, p2.PROMPT, max_mensajes=p2.MAX_MENSAJES,
                                decidir=p5.decidir, redactar=p5.redactar, filtro_entrada=p5.filtro_entrada,
                                checkpointer=checkpointer, store=store)
usuario = input("Tu nombre de usuario (para la memoria de largo plazo) [editora]: ").strip() or "editora"
motor.conversacion_interactiva(agente, usuario=usuario, hilo=f"{usuario}-{auditoria.SESION}")
