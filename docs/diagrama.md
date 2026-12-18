# Diagrama · PeerFlow AI local (Unidad 5)

```mermaid
flowchart LR
  E([Editor<br/>terminal]) -->|1 solicitud| G[main.py<br/>guardia de salida + log]
  subgraph PC["Laptop del editor (todo en esta caja corre local)"]
    G --> A[nodo agente<br/>LangGraph]
    A -->|2 prompt + 8 herramientas<br/>HTTP 127.0.0.1:8000/v3| M[(OpenVINO Model Server<br/>Qwen3-4B INT4 · GPU)]
    M -->|3 tool_calls| A
    A -->|4| H{nodo herramientas<br/>política en código}
    H -->|nivel 1-2| T[verificar_formato · proponer_revisores<br/>listar/leer envíos · registrar_decision]
    H -->|nivel 3: enviar_correo| I[[interrupt<br/>¿aprobar?]]
    I -->|5 aprobar/rechazar| E
    T --> D[(revista.py datos sintéticos<br/>SQLite memoria)]
    H --> L[(logs/auditoria.jsonl)]
    G --> L
  end
  H -. solo si MODO_RED=openalex .-> O[(api.openalex.org)]
  H -. bloqueado por la guardia .-x X[(cualquier otro dominio:<br/>Gemini, LangSmith, MCP)]
```

**Recorrido de una solicitud** («Revisa el formato de M-001, propón dos revisores y prepara los correos»):
1. `main.py` instala la guardia de salida y comprueba que OVMS responde en 127.0.0.1.
2. El nodo **agente** manda el prompt y las 8 herramientas a OVMS; Qwen3-4B (GPU) responde con `verificar_formato(M-001)`.
3. El nodo **herramientas** aplica la política (lista blanca, validación, límites) → permitido → CUMPLE.
4. Vuelve al agente → pide `proponer_revisores` y `registrar_decision` (niveles 1 y 2, sin pausa).
5. Pide `enviar_correo` (nivel 3) → **interrupt**: el editor ve destinatario y texto y escribe `aprobar`.
6. Cada paso deja una línea JSON en `logs/auditoria.jsonl` (inferencia con latencia, veredicto, aprobación).
