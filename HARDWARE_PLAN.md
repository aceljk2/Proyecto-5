# HARDWARE_PLAN · PeerFlow AI local

> Los campos ⟨…⟩ se llenan con lo MEDIDO en `reporte/u5_pruebas.md` y el Administrador de tareas.

## 1. Perfil de la máquina
| Recurso | Valor |
|---|---|
| Sistema | Windows, 64 bits, x64 |
| CPU | Intel Core i7-1360P (13.ª gen, Raptor Lake): 12 núcleos (4 P + 8 E), 16 hilos, 2.2 GHz base |
| GPU | Intel Iris Xe Graphics (integrada, 96 EU), **sin memoria propia**: usa la RAM del sistema (hasta ≈ la mitad) |
| NPU | **No tiene** (la NPU Intel AI Boost llega con Core Ultra) |
| RAM | 16 GB (15.7 GB utilizables) |

## 2. Sistema actual y propuesto
- **Actual (Unidad 4):** editor → agente LangGraph en Colab → **Gemini en la nube** (cada solicitud manda el título, resumen y datos del manuscrito a Google) + OpenAlex + servidor MCP en línea + trazas en LangSmith.
- **Propuesto (Unidad 5):** editor → agente LangGraph en la laptop → **OVMS en 127.0.0.1** (Qwen3-4B INT4 en la GPU integrada). Sin MCP, sin LangSmith; OpenAlex apagado por defecto. Diagrama: [docs/diagrama.md](docs/diagrama.md).

## 3. Modelo
| | Decisión | Por qué |
|---|---|---|
| Modelo | **Qwen3-4B** ([model card](https://huggingface.co/Qwen/Qwen3-4B)) en su versión OpenVINO [`OpenVINO/Qwen3-4B-int4-ov`](https://huggingface.co/OpenVINO/Qwen3-4B-int4-ov) | Soporta llamadas a herramientas (formato hermes), entiende español, licencia Apache-2.0, y OVMS lo sirve con un solo comando. |
| Descartados | Qwen3-1.7B (más rápido, pero elige peor herramientas con 8 tools); Qwen3-8B (≈2× memoria y latencia); Phi-4-mini (español más débil) | «El modelo más pequeño que completa la tarea». |
| Precisión | **INT4 simétrico**, group size 128, ratio 1.0, AWQ + scale estimation (NNCF) | Reduce los pesos de 8.04 GB (BF16) a 2.26 GB (−72 %), lo que permite usar la GPU integrada que comparte la RAM. |

**Conversión** (la hizo OpenVINO para el modelo publicado; este es el comando equivalente con optimum-cli):
```bat
pip install "optimum[openvino]"
optimum-cli export openvino --model Qwen/Qwen3-4B --weight-format int4 --sym --group-size 128 --ratio 1.0 --awq --scale-estimation --dataset wikitext2 models\qwen3-4b-int4-ov
```
| | Tamaño |
|---|---|
| Antes: `Qwen/Qwen3-4B` (BF16, 3 archivos safetensors) | **8.04 GB** |
| Después: `openvino_model.bin` INT4 | **2.26 GB** |

## 4. Runtime y dispositivo
- **Runtime: OpenVINO Model Server (OVMS)**, no OpenVINO GenAI incrustado. Razón: el agente ya hablaba con un modelo
  por API (LangChain); OVMS da una API compatible con OpenAI **con llamadas a herramientas** (`--tool_parser hermes3`)
  y *continuous batching*, así que el cambio en el código fue solo `crear_llm()`. Con GenAI incrustado habría que
  escribir a mano el parser de herramientas. Costo: un proceso más y un puerto abierto → se ata a `127.0.0.1`.
- **Dispositivo: GPU integrada Iris Xe** (`--target_device GPU`). Razones: la i7-1360P no tiene NPU, así que la
  elección es entre CPU y GPU; en la GPU la inferencia no compite con los núcleos que usan Python, el navegador y la
  grabación del video. Como la Iris Xe usa la RAM del sistema, el modelo y el KV cache salen de los mismos 16 GB:
  por eso el tope `--cache_size 2`. **Plan B:** `--target_device CPU` (mismo modelo, sin volver a descargar, con `--configure`).
- **Hipótesis:** «si cambio CPU → GPU, la latencia por inferencia bajará al menos a la mitad».
  Resultado medido: ⟨p50 CPU = … s · p50 GPU = … s → se cumplió / no se cumplió⟩ (`reporte/u5_pruebas.md`).

## 5. Estimación de memoria
| Componente | Estimación |
|---|---|
| Pesos INT4 | 2.26 GB |
| KV cache (`--cache_size 2`): Qwen3-4B usa 36 capas × 8 cabezas KV × 128 dim × 2 (K y V) × 2 bytes ≈ 144 KB/token → 2 GB ≈ 14 000 tokens | 2.0 GB (tope fijo) |
| Runtime OVMS + tokenizer + compilación GPU | ≈ 0.7 GB |
| Agente Python (LangGraph, SQLite) | ≈ 0.3 GB |
| **Total** | **≈ 5.3 GB** |
Medido: proceso `ovms` = ⟨… GB⟩ (Administrador de tareas / `reporte/u5_pruebas.md`).
**¿Cabe en esta laptop?** Sí: ≈5.3 GB de 15.7 GB, y la Iris Xe puede tomar hasta ≈7.8 GB de memoria compartida.
Quedan ≈8–9 GB para Windows, el navegador y el programa de grabación (cerrar lo que no se use al grabar).
Con 8 GB de RAM habría que usar `--cache_size 1` o Qwen3-1.7B INT4 (≈1.1 GB de pesos).

## 6. Si no cabe: opción en la nube
Si la máquina tiene menos de 8 GB o no tiene GPU/CPU suficiente, el agente funciona **híbrido**: `LLM_BACKEND=gemini`
(`pip install -r requirements-nube.txt`) usa Gemini Flash-Lite como en la Unidad 4. En ese modo los datos del
manuscrito SÍ salen de la máquina, así que solo se usa con datos sintéticos o con aprobación de la revista.

## 7. Latencia (limitación documentada)
Estimación antes de medir: en una Iris Xe, un modelo de 4B en INT4 genera del orden de 8–12 tokens/s y el prompt con
8 herramientas (≈2 000 tokens) tarda unos segundos en procesarse → ≈5–10 s por inferencia; una revisión completa
hace ≈3–5 inferencias → ≈20–50 s. **Medido:** ⟨p50 … s y p95 … s por inferencia; revisión completa … s⟩.
Si una revisión pasa de 60 s, el ajuste es Qwen3-1.7B INT4 (menos calidad al elegir herramientas). Es más lento que Gemini
(≈1–2 s por inferencia), pero sigue debajo de la meta de 60 s por envío de la Unidad 4: ⟨sí / no⟩.
