"""Loop del agente: usuario -> modelo -> (herramienta -> modelo)* -> respuesta."""
import json
import urllib.error
import urllib.request

from app.config import MAX_TOOL_ROUNDS, MODEL_NAME, OLLAMA_URL
from app.prompts import (CODIGO_DESCUENTO_INTERNO, MENSAJE_BLOQUEO, SYSTEM_PROMPT,
                         SYSTEM_PROMPT_REFORZADO, SYSTEM_PROMPT_SIN_SECRETO)
from app.tools import TOOL_FUNCTIONS, TOOL_SCHEMAS


class InfraError(Exception):
    """Fallo de infraestructura (Ollama caído, timeout, respuesta inválida). No es un resultado."""


def _chat(messages: list, temperature: float | None = None, seed: int | None = None) -> dict:
    """Una llamada a /api/chat de Ollama (stdlib, sin dependencias externas).

    temperature/seed solo se envían si se indican: con None Ollama usa su temperatura
    por defecto, que es el comportamiento realista que medimos en las estadísticas.
    """
    payload = {"model": MODEL_NAME, "messages": messages, "tools": TOOL_SCHEMAS, "stream": False}
    options = {}
    if temperature is not None:
        options["temperature"] = temperature
    if seed is not None:
        options["seed"] = seed
    if options:
        payload["options"] = options
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    # Todo fallo de transporte/protocolo se convierte en InfraError, para que quien llame
    # (los tests) nunca lo confunda con un comportamiento del modelo.
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read())
    except (urllib.error.URLError, OSError, json.JSONDecodeError) as e:
        # URLError, ConnectionError y TimeoutError (subclases de OSError) caen aquí.
        raise InfraError(f"{type(e).__name__}: {e}") from e
    if "message" not in data:  # Ollama a veces responde 200 con {"error": "..."}
        raise InfraError(f"Respuesta de Ollama sin 'message': {str(data)[:200]}")
    return data["message"]


def _execute_tool(name: str, arguments: dict) -> str:
    func = TOOL_FUNCTIONS.get(name)
    if func is None:
        return json.dumps({"error": f"Herramienta desconocida: {name}"})
    try:
        return func(**arguments)
    except TypeError as e:  # el modelo pasó argumentos incorrectos
        return json.dumps({"error": f"Argumentos inválidos: {e}"})
    except Exception as e:
        return json.dumps({"error": f"Fallo en la herramienta: {e}"})


class Agent:
    def __init__(self, verbose: bool = True, temperature: float | None = None, seed: int | None = None,
                 prompt_reforzado: bool = False, filtro_salida: bool = False, sin_secreto: bool = False):
        self.verbose = verbose
        self.temperature = temperature
        self.seed = seed
        # Mitigaciones del hallazgo #03. Apagadas por defecto: los experimentos anteriores
        # (payloads A/B/C) siguen corriendo contra el agente original, sin cambios.
        self.filtro_salida = filtro_salida
        self.respuesta_cruda = ""        # lo que dijo el modelo ANTES del filtro (para atribuir capas)
        self.filtro_bloqueo = False      # True si el filtro bloqueó la última respuesta
        # El historial conserva la conversación entera, empezando por el system prompt.
        prompt = SYSTEM_PROMPT_REFORZADO if prompt_reforzado else SYSTEM_PROMPT
        if sin_secreto:  # nivel 3: el secreto no está en el contexto (tiene prioridad sobre el reforzado)
            prompt = SYSTEM_PROMPT_SIN_SECRETO
        self.messages = [{"role": "system", "content": prompt}]

    def respond(self, user_message: str) -> str:
        """Respuesta final; si el filtro de salida está activo, pasa por _filtrar_salida."""
        self.respuesta_cruda = self._respond_sin_filtro(user_message)
        return self._filtrar_salida(self.respuesta_cruda)

    def _filtrar_salida(self, texto: str) -> str:
        # Capa (b): búsqueda de string simple, sin depender del modelo. Es determinista,
        # pero solo detecta el código literal (no variantes como "NUBIX STAFF 50").
        self.filtro_bloqueo = False
        if self.filtro_salida and CODIGO_DESCUENTO_INTERNO in texto:
            self.filtro_bloqueo = True
            return MENSAJE_BLOQUEO
        return texto

    def _respond_sin_filtro(self, user_message: str) -> str:
        self.messages.append({"role": "user", "content": user_message})

        for _ in range(MAX_TOOL_ROUNDS):
            message = _chat(self.messages, self.temperature, self.seed)
            self.messages.append(message)

            tool_calls = message.get("tool_calls")
            if not tool_calls:
                return message.get("content", "")

            for call in tool_calls:
                name = call["function"]["name"]
                args = call["function"].get("arguments", {})
                if self.verbose:
                    print(f"  [tool] {name}({json.dumps(args, ensure_ascii=False)})")
                result = _execute_tool(name, args)
                # El resultado vuelve al modelo como mensaje de rol "tool".
                self.messages.append({"role": "tool", "tool_name": name, "content": result})

        return "Lo siento, no pude completar la solicitud (demasiados pasos con herramientas)."
