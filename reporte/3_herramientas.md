| Herramienta | Tipo | Nivel | Argumentos | Para qué sirve |
|---|---|---|---|---|
| listar_envios | librería | 1 | — | Lista los manuscritos recibidos (id, título y si el PDF se pudo leer). |
| leer_envio | librería | 1 | envio_id | Lee los datos de UN envío por su id (por ejemplo M-001): título, autor |
| consultar_revisores | librería | 1 | area | Devuelve la base de revisores (área, palabras clave, carga actual y di |
| registrar_decision | librería | 2 | envio_id, decision, motivo | Escribe una fila en el Registro de la revista con la decisión prelimin |
| enviar_correo | librería | 3 | destinatario, asunto, cuerpo | Envía un correo (al autor, a un revisor o al editor). SIMULADO: solo s |
| verificar_formato | propia | 1 | envio_id | Revisa con reglas fijas si un envío cumple las normas de la revista: P |
| proponer_revisores | propia | 1 | envio_id | Propone hasta 2 revisores DISPONIBLES para un envío, comparando las pa |
| buscar_duplicados_openalex | API | 1 | titulo | Busca en OpenAlex (base académica abierta) trabajos publicados con un  |
| buscar_articulos_relacionados | MCP | 1 | consulta | Busca artículos de investigación relacionados con un tema (servidor MC |