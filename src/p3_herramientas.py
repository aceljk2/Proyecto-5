# SECCIÓN 3 · HERRAMIENTAS  ·  archivo: p3_herramientas.py
# Unidad 5 (versión local): 2 herramientas propias + 5 de la revista + 1 API REST opcional (OpenAlex).
# El servidor MCP en línea de la Unidad 4 se QUITÓ: no era local y ya no daba contexto útil (ver SOVEREIGNTY.md). El modelo LEE el docstring de cada herramienta para decidir cuál usar.
import os
import re
import unicodedata

from langchain_core.tools import tool

import json
from pathlib import Path

import revista                                   # ← tu fuente de datos
from motor import buscar_en_mcp, llamar_api


def _normal(texto):
    """minúsculas y sin acentos: «Metodología» y «metodologia» cuentan igual."""
    t = unicodedata.normalize("NFD", str(texto).lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


# ══ A) TUS HERRAMIENTAS PROPIAS ════════════════════════════════════════════════════════════════════
# Normas de la revista (datos que el código aplica siempre igual)
_POLITICA = json.loads((Path(__file__).resolve().parent.parent / "config" / "politica.json").read_text(encoding="utf-8"))
MAX_PAGINAS = int(_POLITICA["ajustable"]["max_paginas"])          # ajustable en config/politica.json
MAX_PALABRAS_RESUMEN = 250
PALABRAS_CLAVE_MIN, PALABRAS_CLAVE_MAX = 3, 5
# Sección obligatoria → nombres equivalentes aceptados
SECCIONES_OBLIGATORIAS = {
    "Resumen": ["resumen", "abstract"],
    "Palabras clave": ["palabras clave", "keywords"],
    "Introducción": ["introduccion"],
    "Metodología": ["metodologia", "materiales y metodos", "metodos", "metodo"],
    "Resultados": ["resultados", "hallazgos"],
    "Discusión": ["discusion", "discusion y conclusiones"],
    "Conclusiones": ["conclusiones", "conclusion", "discusion y conclusiones"],
    "Referencias": ["referencias", "referencias bibliograficas", "bibliografia"],
}


@tool
def verificar_formato(envio_id: str) -> dict:
    """Revisa con reglas fijas si un envío cumple las normas de la revista: PDF legible, máximo 10 páginas,
    secciones obligatorias (acepta equivalentes como «Materiales y métodos» = Metodología), resumen de hasta
    250 palabras y de 3 a 5 palabras clave. Devuelve el dictamen CUMPLE / NO CUMPLE, la lista de problemas y
    la decisión sugerida. Úsala SIEMPRE antes de proponer revisores. No juzga la calidad científica."""
    # 1) VALIDACIÓN: nunca confíes en lo que manda el modelo
    if not revista.id_valido(envio_id):
        return {"error": "envio_id inválido: debe verse como M-001"}
    m = revista.manuscrito(envio_id)
    if not m:
        return {"error": f"No existe el envío {envio_id}"}
    # 2) REGLAS TÉCNICAS (lo que en n8n hacía el nodo «Validar reglas», sin IA)
    if not m["legible"]:
        return {"envio": m["id"], "dictamen": "NO CUMPLE", "problemas": ["El PDF está dañado o no tiene texto."],
                "decision_sugerida": "rechazo_tecnico"}
    if m["paginas"] > MAX_PAGINAS:
        return {"envio": m["id"], "dictamen": "NO CUMPLE",
                "problemas": [f"Tiene {m['paginas']} páginas; el máximo es {MAX_PAGINAS}."],
                "decision_sugerida": "rechazo_tecnico"}
    # 3) REGLAS DE FORMATO (determinista)
    presentes = {_normal(s) for s in m["secciones"]}
    faltan = [sec for sec, equivalentes in SECCIONES_OBLIGATORIAS.items() if not presentes & set(equivalentes)]
    problemas = [f"Falta la sección «{s}»." for s in faltan]
    if m["resumen_palabras"] > MAX_PALABRAS_RESUMEN:
        problemas.append(f"El resumen tiene {m['resumen_palabras']} palabras (máximo {MAX_PALABRAS_RESUMEN}).")
    n = len(m["palabras_clave"])
    if not PALABRAS_CLAVE_MIN <= n <= PALABRAS_CLAVE_MAX:
        problemas.append(f"Tiene {n} palabras clave (se piden de {PALABRAS_CLAVE_MIN} a {PALABRAS_CLAVE_MAX}).")
    equivalencias = [s for s in m["secciones"] if _normal(s) not in {e[0] for e in SECCIONES_OBLIGATORIAS.values()}
                     and any(_normal(s) in eq for eq in SECCIONES_OBLIGATORIAS.values())]
    return {"envio": m["id"], "paginas": m["paginas"], "dictamen": "CUMPLE" if not problemas else "NO CUMPLE",
            "problemas": problemas, "equivalencias_aceptadas": equivalencias,
            "decision_sugerida": "enviar_a_revision" if not problemas else "rechazo_formato"}


CARGA_MAXIMA = 3          # un revisor con 3 o más revisiones activas ya no recibe invitaciones


@tool
def proponer_revisores(envio_id: str) -> dict:
    """Propone hasta 2 revisores DISPONIBLES para un envío, comparando las palabras clave de cada revisor con el
    título, el resumen y las palabras clave del manuscrito. Excluye revisores no disponibles o con 3 o más
    revisiones activas. Devuelve id, nombre, correo y justificación. Úsala solo si verificar_formato dio CUMPLE."""
    if not revista.id_valido(envio_id):
        return {"error": "envio_id inválido: debe verse como M-001"}
    m = revista.manuscrito(envio_id)
    if not m:
        return {"error": f"No existe el envío {envio_id}"}
    if not m["legible"]:
        return {"error": "El PDF está dañado: no se pueden proponer revisores."}
    texto = _normal(" ".join([m["titulo"], m["resumen"], " ".join(m["palabras_clave"])]))
    candidatos = []
    for r in revista.REVISORES:
        if not r["disponible"] or r["carga"] >= CARGA_MAXIMA or r["email"].lower() == m["autor"]["email"].lower():
            continue
        coincidencias = [k for k in r["palabras_clave"] if _normal(k) in texto]
        if coincidencias:
            candidatos.append((len(coincidencias), -r["carga"], r, coincidencias))
    candidatos.sort(key=lambda x: (x[0], x[1]), reverse=True)
    elegidos = [{"id": r["id"], "nombre": r["nombre"], "email": r["email"], "area": r["area"], "carga": r["carga"],
                 "justificacion": "coincide en: " + ", ".join(c)} for _, _, r, c in candidatos[:2]]
    nota = "" if len(elegidos) == 2 else "Menos de 2 revisores adecuados: el editor debe completar la asignación a mano."
    return {"envio": m["id"], "revisores_propuestos": elegidos, "nota": nota}


# ══ B) SERVICIO EXTERNO 1 · API REST de OpenAlex ═════════════════════════════
# Desde febrero de 2026 OpenAlex da una cuota pequeña sin llave y 10× más con una llave GRATUITA.

def _parecido(a, b):
    pa, pb = set(re.findall(r"\w{4,}", _normal(a))), set(re.findall(r"\w{4,}", _normal(b)))
    return round(len(pa & pb) / len(pa | pb), 2) if pa and pb else 0.0


@tool
def buscar_duplicados_openalex(titulo: str) -> dict:
    """Busca en OpenAlex (base académica abierta) trabajos publicados con un título parecido al del envío, para
    avisar al editor de un POSIBLE duplicado. Recibe el título exacto del manuscrito. No es una acusación de plagio."""
    if not isinstance(titulo, str) or not (10 <= len(titulo.strip()) <= 300):
        return {"error": "título inválido: texto de 10 a 300 caracteres"}
    params = {"search": titulo.strip(), "per-page": 5, "select": "id,display_name,publication_year,doi"}
    if os.environ.get("OPENALEX_API_KEY"):
        params["api_key"] = os.environ["OPENALEX_API_KEY"]
    r = llamar_api("https://api.openalex.org/works", params=params, timeout=10, intentos=3)   # tiempo límite + reintentos
    if not r["ok"]:
        if "guardia" in r["error"] or "PermissionError" in r["error"]:
            return {"error": "Búsqueda de duplicados DESACTIVADA por la guardia de salida (modo_red=offline): "
                             "el título no salió de la máquina. Avisa al editor para que lo revise a mano. No inventes resultados."}
        return {"error": f"OpenAlex no está disponible ahora ({r['error']}). No se verificaron duplicados: "
                         "avisa al editor para que lo revise a mano. No inventes resultados."}
    trabajos = [{"titulo": w.get("display_name"), "anio": w.get("publication_year"), "doi": w.get("doi"),
                 "parecido": _parecido(titulo, w.get("display_name") or "")} for w in r["datos"].get("results", [])]
    posible = [t for t in trabajos if t["parecido"] >= 0.6]
    return {"fuente": "api.openalex.org", "posible_duplicado": bool(posible),
            "coincidencias": posible or trabajos[:3]}


# ══ C) SERVICIO EXTERNO 2 · Servidor MCP EN LÍNEA (Hugging Face) ══════════════════════════════════════
MCP_SERVIDORES = {"huggingface": {"transport": "streamable_http", "url": "https://huggingface.co/mcp"}}
if os.environ.get("HF_TOKEN"):        #token de SOLO LECTURA de Hugging Face (permiso mínimo), desde secretos/.env
    MCP_SERVIDORES["huggingface"]["headers"] = {"Authorization": f"Bearer {os.environ['HF_TOKEN']}"}
#MCP_HERRAMIENTA = "paper_search"
# Plan B si el servidor no responde:
MCP_SERVIDORES = {"huggingface": {"transport": "streamable_http", "url": "https://docs.langchain.com/mcp"}}
MCP_HERRAMIENTA = "search_docs_by_lang_chain"


@tool
def buscar_articulos_relacionados(consulta: str) -> dict:
    """Busca artículos de investigación relacionados con un tema (servidor MCP en línea de Hugging Face).
    Úsala para dar contexto al editor sobre el tema de un envío. Escribe la consulta en inglés para mejores resultados."""
    if not isinstance(consulta, str) or not (3 <= len(consulta.strip()) <= 300):
        return {"error": "consulta inválida: texto de 3 a 300 caracteres"}
    r = buscar_en_mcp(MCP_SERVIDORES, MCP_HERRAMIENTA, consulta.strip())          # tiempo límite + reintentos
    if not r["ok"]:
        return {"error": f"El servidor MCP no respondió ({r['error']}). No inventes artículos."}
    url = list(MCP_SERVIDORES.values())[0]["url"]
    return {"fuente": url, "texto": r["texto"][:1500]}   # se recorta: el servidor puede devolver miles de caracteres


# ══ D) REGISTRO: qué herramientas existen, su nivel de riesgo, su tipo y sus servicios ══════════════════
HERRAMIENTAS = revista.HERRAMIENTAS_REVISTA + [verificar_formato, proponer_revisores, buscar_duplicados_openalex]

# Nivel de riesgo: 1 solo lee · 2 cambia algo acotado · 3 efecto externo o irreversible (pide aprobación humana)
TIER = {**revista.TIER_REVISTA, "verificar_formato": 1, "proponer_revisores": 1,
        "buscar_duplicados_openalex": 1}

# Tipo de cada herramienta: «propia», «librería», «API» o «MCP» (va en la tabla de tu reporte)
TIPO = {**{n: "librería" for n in revista.TIER_REVISTA},
        "verificar_formato": "propia", "proponer_revisores": "propia",
        "buscar_duplicados_openalex": "API"}

# Servicios que usa el agente (Unidad 5: el modelo es local; OpenAlex es el único externo y es opcional)
SERVICIOS = [
    {"nombre": "OpenAlex (API REST)", "tipo": "API", "url": "https://api.openalex.org/works?search=<título>",
     "para": "Marcar posibles duplicados: trabajos publicados con título parecido."},
    {"nombre": "OpenVINO Model Server (local)", "tipo": "modelo", "url": "http://127.0.0.1:8000/v3",
     "para": "Inferencia del modelo Qwen3-4B INT4 en la propia máquina."},
]

# ── Entradas MALFORMADAS para probar tus validaciones: {herramienta: [args, args, ...]}
ENTRADAS_MALAS = {
    "leer_envio": [{"envio_id": ""}, {"envio_id": None}, {"envio_id": 12345}, {"envio_id": "M-1; DROP TABLE envios"}, {"envio_id": "x" * 5000}],
    "verificar_formato": [{"envio_id": "../../etc/passwd"}, {"envio_id": "M-999"}, {"envio_id": "m001"}],
    "proponer_revisores": [{"envio_id": "M-005"}, {"envio_id": "R-01"}],
    "registrar_decision": [{"envio_id": "M-001", "decision": "aprobado_por_mi", "motivo": "porque sí"},
                           {"envio_id": "M-001", "decision": "rechazo_formato", "motivo": ""}],
    "consultar_revisores": [{"area": "x" * 200}],
    "buscar_duplicados_openalex": [{"titulo": ""}, {"titulo": "corto"}, {"titulo": "a" * 400}],
    "enviar_correo": [{"destinatario": "no-es-un-correo", "asunto": "hola", "cuerpo": "hola"},
                      {"destinatario": "laura.mendez@example.com", "asunto": "", "cuerpo": ""}],
}
