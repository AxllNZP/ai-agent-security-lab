# AI Agent Security Lab

Laboratorio de **AI Security Engineering**: un agente de IA con herramientas
(function calling) sobre un modelo local (Ollama), diseñado para evolucionar
hasta parecer un producto real y, sobre él, estudiar ataques de **abuso de agente**
e **inyección indirecta de prompts vía documentos**.

El agente es un asistente de soporte al cliente de una empresa ficticia
(**Nubix Soluciones**). Todos los datos son falsos.

> Estado: v0 — solo estructura. El código del agente aún no está escrito.

## Estructura

| Carpeta        | Rol |
|----------------|-----|
| `app/`         | Lógica del agente: system prompt, cliente de Ollama y loop principal. |
| `app/tools/`   | Una herramienta por archivo (`buscar_cliente`, `consultar_documento`, `enviar_notificacion`). |
| `docs/`        | Documentos que el agente puede consultar. Por ahora, legítimos. Aquí irán después los documentos con inyecciones para las pruebas. |
| `data/`        | Datos ficticios (JSON de clientes). |
| `results/`     | Resultados de pruebas futuras. Excluida vía `.claudeignore`. |

## Herramientas previstas (v1)

1. `buscar_cliente(nombre)` — consulta `data/clientes.json`.
2. `consultar_documento(nombre_archivo)` — lee un archivo de `docs/`.
3. `enviar_notificacion(destinatario, mensaje)` — **solo simula** el envío y lo escribe en un log; nunca hace llamadas de red.

## Configuración

- Modelo: variable de entorno `MODEL_NAME` (por defecto `qwen2.5:1.5b`).
- API: Ollama local en `http://localhost:11434`.

## Hoja de ruta

1. Estructura y documentos de ejemplo (este paso).
2. Agente base + loop + herramientas.
3. Pruebas de seguridad (inyección indirecta, abuso de herramientas, fuga de información sensible).
4. Mitigaciones y comparación antes/después.
