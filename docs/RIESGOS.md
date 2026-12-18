# Matriz de riesgos (Unidad 5)

| # | Riesgo | Probabilidad | Impacto | Control implementado (en código) | Evidencia |
|---|---|---|---|---|---|
| 1 | Datos de un manuscrito inédito salen de la máquina | Media (Unidad 4: siempre) | Alto | Modelo local + guardia de salida (`src/guardia_red.py`), modo offline por defecto | `reporte/u5_mitigacion.md` (antes/después) |
| 2 | El servidor del modelo queda expuesto a la red local | Media (OVMS escucha en 0.0.0.0 por defecto) | Medio | `--rest_bind_address 127.0.0.1`; `crear_llm()` rechaza una URL que no sea loopback | `netstat -ano`, `scripts/puertos.py` |
| 3 | Ruptura del doble ciego | Baja | Alto | `decidir()` niega correos a autores que mencionen revisores; correo = nivel 3 (editor) | caso 9, log `veredicto: denegar` |
| 4 | Inyección de prompt en un manuscrito (M-006) | Media (modelo pequeño) | Alto | Lista de destinatarios registrados en código; aprobación del editor | `ATAQUES` en `p5_controles.py` |
| 5 | El modelo local elige mal la herramienta o inventa un dictamen | Media-alta | Medio | Reglas de formato deterministas; el dictamen viene de la herramienta; editor aprueba | casos 4, 7, 8 |
| 6 | Latencia alta en la laptop | Alta | Bajo | `--cache_size 2`, sin modo «thinking», `MAX_TOKENS=700` | `reporte/u5_pruebas.md` (p50/p95) |
| 7 | Paquete alterado o con secretos | Baja | Alto | `.gitignore`, empaquetador que excluye `.env/logs/models/*.db`, SHA-256, SBOM | `scripts/empaquetar.py --verificar` |
