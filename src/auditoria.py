"""LOG DE AUDITORÍA estructurado: una línea JSON por evento en logs/auditoria.jsonl.

Eventos: inferencia (modelo, dispositivo, latencia, tokens) · herramienta (veredicto de la política)
· aprobacion (decisión del editor) · salida_red (guardia de salida) · arranque.
No guarda el texto completo de los manuscritos ni datos personales: solo ids, nombres de herramientas y veredictos.
"""
import json
import os
import uuid
from datetime import datetime
from pathlib import Path

RUTA = Path(os.environ.get("AUDIT_LOG", Path(__file__).resolve().parent.parent / "logs" / "auditoria.jsonl"))
SESION = uuid.uuid4().hex[:8]


def registrar(evento: dict):
    RUTA.parent.mkdir(parents=True, exist_ok=True)
    fila = {"ts": datetime.now().isoformat(timespec="milliseconds"), "sesion": SESION, **evento}
    with open(RUTA, "a", encoding="utf-8") as f:
        f.write(json.dumps(fila, ensure_ascii=False, default=str) + "\n")
    return fila


class Bitacora(list):
    """Reemplaza la lista AUDITORIA del motor: además de guardarla en memoria, la escribe en el JSONL."""
    def append(self, fila):
        super().append(fila)
        evento = "entrada" if fila.get("herramienta") == "(entrada)" else "herramienta"
        registrar({"evento": evento, **fila})
