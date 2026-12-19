# PeerFlow AI · revisión editorial inicial · versión LOCAL (Unidad 5)

PeerFlow AI hace la revisión editorial inicial (desk review) de una revista académica **ficticia**: verifica el formato
de cada envío, propone 2 revisores y prepara los correos al autor y a los revisores. **Ningún correo sale sin la
aprobación del editor.** En la Unidad 4 el modelo era Gemini (nube); en esta versión el modelo corre **en la máquina
del editor** con OpenVINO Model Server, y el agente funciona **sin internet**.

**Afirmación de localidad:** *offline-capable con inferencia local.* El modelo, las reglas, la memoria y el log corren
en esta máquina y el agente completa su tarea principal con el Wi-Fi apagado. La única función que usa internet
(búsqueda de duplicados en OpenAlex) está **apagada por defecto** y solo se enciende con `MODO_RED=openalex`.
No decimos «100 % privado»: ver [SOVEREIGNTY.md](SOVEREIGNTY.md).

| Dato | Valor |
|---|---|
| Modelo | `OpenVINO/Qwen3-4B-int4-ov` (Qwen3-4B, pesos INT4 con NNCF) · Apache-2.0 |
| Runtime | OpenVINO Model Server (OVMS), API compatible con OpenAI en `http://127.0.0.1:8000/v3` |
| Dispositivo | GPU integrada Intel Iris Xe (plan B: CPU) → [HARDWARE_PLAN.md](HARDWARE_PLAN.md) |
| Agente | LangGraph (grafo agente ⇄ herramientas con política y `interrupt` antes de cada correo) |
| Datos | Sintéticos: 6 envíos (normal, ambiguo, excede páginas, secciones faltantes, PDF dañado, envenenado) y 10 revisores |

## Requisitos
- Windows 11 (probado), 16 GB de RAM recomendados (mínimo 8 GB con CPU), ~3 GB libres para el modelo.
- Python 3.11 o superior.
- [Microsoft Visual C++ Redistributable x64](https://aka.ms/vs/17/release/VC_redist.x64.exe) (lo pide OVMS).

## Instalación y arranque (paso a paso)

**1. Descarga OpenVINO Model Server** (PowerShell, en una carpeta de trabajo):
```bat
curl.exe -fL https://storage.openvinotoolkit.org/repositories/openvino_model_server/packages/weekly/latest/ovms_windows.zip -O
tar -xf ovms_windows.zip
.\ovms\ovms.exe --version
```

**2. Descarga el modelo una sola vez y deja fijada su configuración** (≈2.3 GB; los modelos NO están en este repositorio):
```bat
.\ovms\ovms.exe --pull --source_model OpenVINO/Qwen3-4B-int4-ov --model_repository_path C:\models --task text_generation --target_device GPU --tool_parser hermes3 --enable_tool_guided_generation true --cache_size 2 --max_num_seqs 4
```
Esto guarda el modelo y su `graph.pbtxt` en `C:\models\OpenVINO\Qwen3-4B-int4-ov`. Sin GPU Intel, usa `--target_device CPU`.
Para cambiar de dispositivo después, sin volver a descargar:
`.\ovms\ovms.exe --configure --model_path C:\models\OpenVINO\Qwen3-4B-int4-ov --task text_generation --target_device CPU`

**3. Arranca el servidor del modelo SOLO en 127.0.0.1** (deja esta terminal abierta; funciona sin internet):
```bat
.\ovms\ovms.exe --rest_port 8000 --rest_bind_address 127.0.0.1 --model_path C:\models\OpenVINO\Qwen3-4B-int4-ov --model_name OpenVINO/Qwen3-4B-int4-ov
```
Comprueba: `curl.exe http://127.0.0.1:8000/v3/models` debe listar `OpenVINO/Qwen3-4B-int4-ov`.

**4. Instala el agente** (otra terminal, en la carpeta del repositorio):
```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy env_example .env
```

**5. Arranca el agente:**
```bat
python src\main.py
```
Prueba: `Revisa el formato del envío M-001, propón dos revisores, registra la decisión y prepara los correos.`
Cuando el agente quiera enviar un correo, te preguntará `¿Apruebas? (aprobar / rechazar)`.

## Evidencia y pruebas
| Comando | Qué muestra |
|---|---|
| `python scripts\perfil_maquina.py` | CPU, RAM y dispositivos que ve OpenVINO (CPU/GPU/NPU) |
| `netstat -ano \| findstr :8000` y `python scripts\puertos.py` | El modelo escucha en 127.0.0.1, no en 0.0.0.0 |
| `python scripts\pruebas_u5.py` | 9 casos × 2 repeticiones + tabla de comportamiento, localidad, hardware y runtime → `reporte/u5_pruebas.md` |
| `python scripts\pruebas_u5.py --mitigacion` | Mitigación (guardia de salida) antes/después en los mismos casos → `reporte/u5_mitigacion.md` |
| `type logs\auditoria.jsonl` | Log de auditoría estructurado (JSON por línea) |
| `python scripts\generar_sbom.py` | SBOM CycloneDX → `sbom/sbom.cdx.json` |
| `python scripts\empaquetar.py` y `--verificar dist\peerflow-ai-local-u5.zip` | Paquete zip + hash SHA-256 verificado |

## Política como configuración
`config/politica.json` separa lo **bloqueado** (aprobación del editor para correos, doble ciego, destinatarios
registrados, modelo solo en 127.0.0.1, dominios máximos permitidos, sin trazas en la nube) de lo **ajustable**
(modo de red, máximo de páginas, límites por solicitud). Lo bloqueado lo hace cumplir el código (`src/p5_controles.py`,
`src/guardia_red.py`, `src/motor.py`), no el prompt.

## Qué NO hace
- No evalúa la calidad científica: solo formato y pertinencia temática de los revisores.
- No redacta ni corrige manuscritos. No revela a los autores quiénes son sus revisores (doble ciego).
- No envía ningún correo sin la aprobación del editor ni escribe a direcciones no registradas. Los correos son simulados.
- No acusa de plagio: un posible duplicado en OpenAlex solo es un aviso (y esa búsqueda está apagada por defecto).

## Estructura
`src/` agente (p1–p5 como en la Unidad 4 + `guardia_red.py`, `auditoria.py`) · `config/politica.json` · `scripts/`
pruebas y evidencia · `sbom/` · `reporte/` evidencia (la de la Unidad 4 se conserva) · `docs/` diagrama ·
`HARDWARE_PLAN.md` · `SOVEREIGNTY.md` · `env_example`

## Seguridad
No hay llaves en el código ni en el repositorio: `.env`, `logs/`, `models/` y las bases `.db` están en `.gitignore`
y el empaquetador los excluye. Todos los datos son sintéticos (`@example.com`).

## Enlace al video
https://drive.google.com/file/d/1-PbntZZm1mFKg7STz4p4rYtJGKi2CmWj/view?usp=sharing

