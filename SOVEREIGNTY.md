# SOVEREIGNTY · revisión de soberanía y decisión de liberación

## Afirmación
**Offline-capable con inferencia local.** No «100 % privado»: un modelo local no basta para garantizar soberanía,
porque el modelo, el runtime y las librerías vienen de terceros, se descargan por internet y pueden traer
telemetría o vulnerabilidades; y porque el agente puede llamar servicios externos desde sus herramientas.

## Inventario de componentes (9 de 13 corren en esta máquina)
| # | Componente | ¿Local? | Cuándo usa la red | Control |
|---|---|---|---|---|
| 1 | Agente LangGraph (`src/`) | ✔ | nunca | guardia de salida |
| 2 | OpenVINO Model Server | ✔ | nunca al servir (`--model_path`) | escucha solo en 127.0.0.1 |
| 3 | Modelo Qwen3-4B INT4 | ✔ | — | hash SHA-256 en el SBOM |
| 4 | Reglas de formato y revisores | ✔ | nunca | código determinista |
| 5 | Datos de la revista (sintéticos) | ✔ | nunca | — |
| 6 | Memoria SQLite (`memoria_agente.db`) | ✔ | nunca | fuera del repo (`.gitignore`) |
| 7 | Log de auditoría (`logs/auditoria.jsonl`) | ✔ | nunca | fuera del repo |
| 8 | Política y guardia de salida | ✔ | — | `config/politica.json` |
| 9 | Interfaz de terminal | ✔ | — | — |
| 10 | OpenAlex (duplicados) | ✘ | solo con `MODO_RED=openalex` | apagado por defecto; lista de dominios |
| 11 | Hugging Face | ✘ | solo para descargar el modelo (1 vez) | luego se sirve desde disco |
| 12 | PyPI / descarga de OVMS | ✘ | solo al instalar | versiones fijadas + SBOM |
| 13 | Gemini (opción en la nube) | ✘ | solo con `LLM_BACKEND=gemini` | no se usa en la demo |

## ¿Qué datos sí salen de la máquina?
- En modo `offline` (por defecto): **ninguno** durante la operación; la guardia bloquea y registra cualquier intento
  (`evento: salida_red, veredicto: bloqueada`).
- En modo `openalex`: el **título** del manuscrito sale a `api.openalex.org` (no el resumen ni el autor).
- Al instalar: las peticiones de descarga a Hugging Face, PyPI y storage.openvinotoolkit.org (sin datos de la revista).

## Lo que se aceptó y por qué
- **OpenAlex**: aporta un aviso de duplicado que no puede hacerse local sin una copia de la base; se acepta solo
  bajo decisión del editor y solo con el título.
- **Descargas de terceros**: se aceptan porque no llevan datos de la revista; se fijan versiones y se verifica el paquete con SHA-256.

## Lo que NO se probó (riesgo que queda)
- No se auditó si OVMS u OpenVINO envían telemetría propia: la guardia solo cubre el proceso de Python. La prueba con
  el Wi-Fi apagado demuestra que el agente **no necesita** la red, no que ningún proceso la intente usar.
- No se probó con manuscritos reales ni con usuarios distintos al editor (no hay control de acceso por usuario).
- La guardia permite todo lo que va a 127.0.0.1: un proxy local mal configurado podría ser una ruta de salida
  (por eso `llamar_api` también revisa el dominio a nivel de aplicación).

## Decisión de liberación
**Liberar como prototipo académico con datos sintéticos: SÍ. Liberar para manuscritos reales: NO, todavía.**

Basada en evidencia, no en confianza: ⟨X⟩/9 casos pasan de forma estable con el modelo local
(`reporte/u5_pruebas.md`), 0 salidas a internet en modo offline y la tarea principal completada con el Wi-Fi apagado
(video, sección 4), mitigación medida antes/después (`reporte/u5_mitigacion.md`), paquete verificado por hash.

Lo que impediría liberarlo en un entorno real: falta control de acceso y cifrado de la memoria SQLite; los correos
son simulados; no hay revisión de telemetría del runtime; el modelo de 4B se equivoca más que Gemini al elegir
herramientas y no se midió su tasa de error con manuscritos reales; y la revista tendría que aprobar el uso de OpenAlex.
