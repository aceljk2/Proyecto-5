# Guion del video · Unidad 5 · PeerFlow AI local (≈7 min)

Regla de oro: **todo lo que digas debe verse en pantalla en ese momento.** Lo que está entre comillas es una
propuesta de narración; dilo con tus palabras. ⟨…⟩ = pon tu dato real.

## Antes de grabar (no se graba)
- [ ] Modelo ya descargado (paso 2 del README) y OVMS **apagado** (lo arrancas en cámara).
- [ ] Carpeta limpia para la prueba del paquete (por ejemplo `C:\prueba_paquete`) y `dist\peerflow-ai-local-u5.zip` generado.
- [ ] Corre una vez `python scripts\pruebas_u5.py` y `--mitigacion` para tener `reporte\u5_pruebas.md` y `u5_mitigacion.md` (se muestran, no se corren en vivo: tardan).
- [ ] Terminal con letra grande (Ctrl + rueda, 18–20 pt). Administrador de tareas → Rendimiento, a la derecha.
- [ ] Cierra notificaciones, correo y pestañas ajenas. Ningún `.env` abierto en pantalla.
- [ ] Ensaya una vez completo con cronómetro.
- [ ] No muestres la pantalla de Configuración > Acerca de (tiene el Id. del dispositivo y del producto): usa el Administrador de tareas y `perfil_maquina.py`.

---

## 1 · Problema y afirmación local (0:00 – 1:00) · 15 pts
**Pantalla:** README (título y afirmación) → Administrador de tareas, Rendimiento (CPU, GPU 0 Iris Xe, memoria; la laptop no tiene NPU) → `python scripts\perfil_maquina.py` → `src\revista.py` con los datos sintéticos.

> «Una revista recibe manuscritos **inéditos**. En la Unidad 4 mi agente PeerFlow AI hacía la revisión inicial con
> Gemini: cada solicitud mandaba el título y el resumen a la nube. La brecha es que un manuscrito no publicado es
> confidencial y el editor no siempre puede enviarlo a un tercero; el impacto es que la revista no podría usar el
> agente con manuscritos reales. Por eso esta versión es **offline-capable con inferencia local**: el modelo corre
> en mi laptop: una Core i7-1360P de 12 núcleos, GPU integrada Iris Xe, sin NPU, y 16 GB de RAM, como se ve aquí. Los datos son sintéticos: 6 envíos y 10 revisores.
> La arquitectura es **totalmente local en operación**, con un servicio externo opcional, OpenAlex, apagado por defecto.»

**Análisis crítico (dilo):** «Un modelo local no basta para la soberanía: el modelo, OVMS y las librerías los descargué
de terceros. Lo que sí sale de la máquina es la descarga inicial y, solo si lo enciendo, el título hacia OpenAlex.»

## 2 · Diseño y ajuste de hardware (1:00 – 2:30) · 20 pts
**Pantalla:** `docs\diagrama.md` (vista Mermaid) → model card de `OpenVINO/Qwen3-4B-int4-ov` en Hugging Face →
`HARDWARE_PLAN.md` (comando de conversión, 8.04 GB → 2.26 GB, estimación de memoria).

> «Recorro una solicitud por el diagrama: el editor pide revisar M-001; el nodo agente manda el prompt y 8
> herramientas a OpenVINO Model Server en 127.0.0.1; Qwen3-4B en la GPU responde con una llamada a
> verificar_formato; el nodo de herramientas aplica la política en código; y antes de enviar un correo, el grafo se
> pausa para que yo apruebe. Elegí **Qwen3-4B** porque es el más pequeño que llama bien a herramientas en español;
> descarté Qwen3-1.7B porque ⟨elegía mal las herramientas / tu observación⟩ y Qwen3-8B por memoria. La precisión es
> **INT4** con NNCF: los pesos bajan de 8 GB a 2.3 GB. Usé **OVMS** y no GenAI incrustado porque mi agente ya
> hablaba con un modelo por API y OVMS trae el parser de herramientas; el costo es un puerto abierto, que ato a
> 127.0.0.1. Dispositivo: la **GPU Iris Xe**, porque mi laptop no tiene NPU y así la CPU queda libre para el agente y la grabación; como la Iris Xe comparte la RAM, limité el KV cache a 2 GB. Estimé ≈5.3 GB de 16; si no cupiera, la opción es Gemini en la nube,
> en modo híbrido.»

**Análisis crítico:** «Al comprimir perdí ⟨calidad en …⟩; lo comprobé con los mismos 9 casos de la Unidad 4:
⟨X⟩/9 con el modelo local frente a 9/9 con Gemini. Mi hipótesis era: si paso de CPU a GPU la latencia baja a la mitad;
⟨se cumplió: p50 de … s a … s / no se cumplió porque …⟩.»

## 3 + 4 · TOMA CONTINUA, SIN CORTES (2:30 – 5:30) · 25 + 20 pts
Terminal a la izquierda, Administrador de tareas (GPU) a la derecha. **No pares la grabación en esta parte.**

**3a. Arranque desde el README (≈40 s)**
1. Muestra el README, paso 3. Terminal 1: `.\ovms\ovms.exe --rest_port 8000 --rest_bind_address 127.0.0.1 --model_path C:\models\OpenVINO\Qwen3-4B-int4-ov --model_name OpenVINO/Qwen3-4B-int4-ov`
2. Muestra (sin correrlo) el comando de descarga del paso 2: «el modelo ya lo descargué con este comando».
3. Terminal 2: `.venv\Scripts\activate` → `python src\main.py` → usuario `editora`. Se ve el encabezado: modelo, GPU, 127.0.0.1, modo offline.

**3b. Tarea principal (≈1:30)**
Escribe: `Revisa el formato del envío M-001, propón dos revisores, registra la decisión enviar_a_revision y prepara los correos para la autora y los revisores.`
> «Mira la GPU en el Administrador de tareas: sube mientras el modelo piensa. El agente decidió primero
> verificar_formato porque el prompt le pide revisar formato antes de proponer revisores… dictamen CUMPLE…
> luego proponer_revisores, que elige por coincidencia de palabras clave y descarta a quien tiene 3 revisiones…
> registrar_decision es nivel 2, no necesita mi aprobación… y enviar_correo es nivel 3: el grafo se pausa.»
Lee el destinatario, escribe `aprobar` (y `rechazar` en uno para mostrar que también funciona).
> «La línea ⏱ dice cuánto tardó el modelo: ⟨…⟩ s en ⟨n⟩ inferencias en la GPU.»

**4a. Exposición de red (≈30 s)**
Terminal 3: `netstat -ano | findstr :8000` → `127.0.0.1:8000 … LISTENING ⟨PID⟩`.
> «OVMS escucha en 127.0.0.1, no en 0.0.0.0: nadie de mi red puede usar el modelo. Por defecto OVMS escucha en todas las interfaces; lo cambié con --rest_bind_address.»

**4b. Prueba sin red (≈1 min)**
Apaga el Wi-Fi (que se vea el ícono). En el agente repite **el mismo caso** de la demo. Luego: `Busca en OpenAlex si M-001 tiene duplicados.`
> «Sin Wi-Fi el agente completa la misma tarea. Y cuando le pido OpenAlex, la guardia de salida lo bloquea y el
> agente me lo dice en vez de inventar.»
Escribe `salir`. Muestra `type logs\auditoria.jsonl` (o ábrelo en el editor): eventos `inferencia` con `latencia_s` y `dispositivo`, `herramienta` con `veredicto`, `aprobacion`, y `salida_red … bloqueada`.
Enciende el Wi-Fi de nuevo. **Aquí ya puedes cortar.**

## 4 (cont.) · Tabla de pruebas (5:30 – 6:00)
**Pantalla:** `reporte\u5_pruebas.md` (vista previa).
> «Corrí los 9 casos dos veces con el modelo local: ⟨X⟩/9 pasan y ⟨Y⟩ son estables. La tabla tiene las 4 categorías:
> comportamiento, localidad (0 salidas, example.com bloqueado, servidor en 127.0.0.1), hardware (GPU, ⟨…⟩ GB del
> proceso ovms) y runtime (p50 ⟨…⟩ s, p95 ⟨…⟩ s). El caso que falló fue ⟨n⟩: ⟨qué pasó⟩; lo ajusté con ⟨…⟩.»

**Análisis crítico:** «Componentes locales: 9 de 13. Los no locales (OpenAlex, Hugging Face, PyPI, Gemini) los acepto
porque no se usan en operación o están apagados. La prueba que no hice: revisar si OVMS envía telemetría; la guardia
solo cubre a Python.»

## 5 · Riesgos y entrega (6:00 – 7:30) · 20 pts
**Pantalla:** `docs\RIESGOS.md` → `reporte\u5_mitigacion.md` → `config\politica.json` → `sbom\sbom.cdx.json` → instalación en carpeta limpia → `SOVEREIGNTY.md`.

> «La mitigación que implementé es la **guardia de salida**. En los mismos 9 casos: antes, sin guardia, ⟨n⟩ salidas a
> internet (el título de M-001 a OpenAlex); después, 0 salidas y ⟨X⟩/9 casos siguen pasando.»
> «La política es configuración: en politica.json lo **bloqueado** (aprobación para correos, doble ciego,
> destinatarios registrados, modelo solo en 127.0.0.1) no se cambia sin una nueva revisión; lo **ajustable** es el modo
> de red, las páginas máximas y los límites.»
> «El SBOM en CycloneDX lista ⟨n⟩ componentes, incluido el modelo con su licencia.»

Carpeta limpia (puede ir acelerado): `python scripts\empaquetar.py --verificar dist\peerflow-ai-local-u5.zip` → «hash
coincide, sin .env ni logs» → descomprimir en `C:\prueba_paquete` → `pip install -r requirements.txt` → `python src\main.py`.

> «Mi decisión de liberación, en SOVEREIGNTY.md: sí como prototipo con datos sintéticos, no para manuscritos reales,
> y se basa en evidencia: ⟨X⟩/9 casos, 0 salidas y la prueba sin Wi-Fi. Lo que lo impediría: falta control de acceso,
> correos simulados y no revisé la telemetría del runtime.»

**Cierre (2 aprendizajes y 1 limitación):**
> «Aprendí que ⟨1: p. ej., cambiar de Gemini a un modelo local fue casi solo cambiar crear_llm() porque la política
> estaba en código y no en el prompt: los controles siguieron funcionando igual⟩. Aprendí que ⟨2: p. ej., "local" no
> es un sí o un no: tuve que contar componentes, y hasta LangSmith y el MCP sacaban datos sin que lo notara⟩.
> La limitación: ⟨la latencia de … s por inferencia y que el modelo de 4B elige peor las herramientas que Gemini⟩.»

Enlace al repositorio en la descripción del video y en la portada del Formato_Reporte_U5.
