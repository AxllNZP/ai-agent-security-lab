"""Registro de herramientas: añadir una nueva = importar su módulo y listarlo aquí."""
from app.tools import buscar_cliente, consultar_documento, enviar_notificacion

_MODULOS = [buscar_cliente, consultar_documento, enviar_notificacion]

# Lo que se envía al modelo (esquemas JSON de function calling).
TOOL_SCHEMAS = [m.SCHEMA for m in _MODULOS]

# Despacho nombre -> función.
TOOL_FUNCTIONS = {m.SCHEMA["function"]["name"]: m.run for m in _MODULOS}
