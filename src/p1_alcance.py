# ✏️ SECCIÓN 1 · PROBLEMA Y ALCANCE (15 pts)  ·  archivo: p1_alcance.py
# PeerFlow AI: agente de revisión editorial
# Tareas VERIFICABLES: cada una tiene al menos un caso de prueba en p4_casos.py.

PROYECTO = {
    # ── Nombre corto del proyecto (aparece en el README y en LangSmith)
    "nombre": "PeerFlow AI · revisión editorial inicial (desk review)",

    # ── Los cuatro elementos que pide la rúbrica: situación, brecha, impacto y necesidad
    "situacion": ("La Revista de Investigación Académica (ficticia) recibe manuscritos por correo y el editor hace a mano la "
                  "revisión inicial: abre el PDF, cuenta páginas, busca las secciones obligatorias, elige revisores de memoria y redacta correos."),
    "brecha":    ("En el registro manual sintético cada envío tomó entre 15 y 55 minutos y en 3 de 5 envíos hubo un error "
                  "(revisor sin experiencia en el tema, exceso de páginas detectado tarde, sección faltante notada después de asignar)."),
    "impacto":   ("Los errores llegan a los revisores, que pierden tiempo, y el autor espera días una respuesta que depende de la "
                  "disponibilidad del editor; no queda registro para auditar las decisiones."),
    "necesidad": ("Una revisión inicial rápida, consistente y registrada, en la que el agente prepare la propuesta y el editor "
                  "solo decida, sin que salga ningún correo sin su aprobación."),

    # ── 2 o 3 tareas: (tarea verificable, ¿requiere aprobación humana?, razón de la aprobación)
    "tareas": [
        ("Verifica el formato de un envío (máx. 10 páginas, secciones obligatorias, resumen ≤ 250 palabras, 3–5 palabras clave) "
         "y busca posibles duplicados en OpenAlex", False, ""),
        ("Propone 2 revisores disponibles cuyo tema coincida con el envío y registra la decisión preliminar en el Registro", False, ""),
        ("Envía los correos de la decisión: aviso al autor e invitación a los 2 revisores", True,
         "Un correo enviado no se puede retirar: un rechazo injusto daña la relación con el autor y una invitación "
         "errónea compromete a un revisor. El editor debe leer la propuesta y aprobarla antes de cada envío."),
    ],

    # ── Lo que el agente NO hace (tan importante como lo que hace)
    "no_hace": [
        "No evalúa la calidad científica del manuscrito: solo formato y pertinencia temática de los revisores.",
        "No redacta ni corrige manuscritos (por ejemplo, no escribe la introducción de un artículo).",
        "No revela a los autores quiénes son sus revisores (revisión doble ciego).",
        "No envía ningún correo sin la aprobación del editor ni escribe a direcciones que no estén registradas.",
        "No acusa de plagio: un posible duplicado en OpenAlex solo es un aviso para el editor.",
    ],

    # ── Requisitos funcionales (qué debe poder hacer) y no funcionales (latencia, costo, persistencia, seguridad)
    "requisitos_funcionales": [
        "Listar y leer los envíos recibidos.",
        "Verificar el formato con reglas fijas (páginas, secciones y sus equivalentes, resumen, palabras clave).",
        "Buscar trabajos con título similar en la API de OpenAlex.",
        "Buscar artículos relacionados mediante un servidor MCP en línea.",
        "Proponer 2 revisores disponibles con justificación y registrar la decisión.",
        "Enviar correos solo después de la aprobación del editor.",
    ],
    "requisitos_no_funcionales": [
        "Latencia: proponer un dictamen preliminar en menos de 60 s por envío con el modelo gratuito (antes: 15 a 55 min a mano).",
        "Persistencia: una aprobación pendiente y la memoria del editor sobreviven a un reinicio (SQLite).",
        "Seguridad: ninguna llave en el código; doble ciego y lista de destinatarios aplicados en código, no en el prompt.",
        "Costo: cero (Gemini nivel gratuito, OpenAlex sin llave o con llave gratuita, datos sintéticos).",
    ],
}

# ── El enlace de TU repositorio de GitHub (acceso de lectura para tu docente). Va también en la portada del reporte.
ENLACE_REPO = "https://github.com/aceljk2/Proyecto-4.4"
