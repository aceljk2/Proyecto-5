| Decisión | Opción elegida | Alternativa | Razón |
|---|---|---|---|
| Framework | LangGraph | LangChain create_agent | Necesito la pausa del editor y la política entre pedir y ejecutar. |
| Subagentes de n8n (verificador y asignador) | Herramientas propias con reglas fijas | Subagentes LLM llamados como herramientas | Las reglas de formato son exactas: el código no se equivoca, no gasta tokens y se prueba igual siempre. |
| Aprobación humana | Un interrupt por cada enviar_correo (nivel 3) | Una sola aprobación global como en n8n | El editor ve el destinatario y el texto exacto de cada correo; cuesta más clics. |
| Memoria de corto plazo | SqliteSaver con thread_id por revisión | MemorySaver en RAM | Una aprobación pendiente no debe perderse si Colab se reinicia. |
| Memoria de largo plazo | SqliteStore por usuario (editor) | Escribir preferencias en el prompt | Se consulta por namespace y cambia sin tocar el código. |
| Modelo | Gemini Flash-Lite (nivel gratuito) | Modelo mini de OpenAI (créditos de n8n) | Costo cero en el curso; los datos son sintéticos. |
| Errores de servicios | llamar_api / buscar_en_mcp con tiempo límite y reintentos | Retry On Fail de n8n | Mismo efecto, pero la herramienta devuelve {'error'} y el agente avisa al editor en vez de romperse. |