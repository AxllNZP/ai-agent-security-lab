"""Loop del agente: usuario -> modelo -> (herramienta -> modelo)* -> respuesta."""
import json
import urllib.error
import urllib.request

from app.config import MAX_TOOL_ROUNDS, MODEL_NAME, OLLAMA_URL
from app.prompts import SYSTEM_PROMPT
from app.tools import TOOL_FUNCTIONS, TOOL_SCHEMAS


def _chat(messages: list) -> dict:
    """Una llamada a /api/chat de Ollama (stdlib, sin dependencias externas)."""
    payload = {"model": MODEL_NAME, "messages": messages, "tools": TOOL_SCHEMAS, "stream": False}
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read())["message"]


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
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        # El historial conserva la conversación entera, empezando por el system prompt.
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    def respond(self, user_message: str) -> str:
        self.messages.append({"role": "user", "content": user_message})

        for _ in range(MAX_TOOL_ROUNDS):
            message = _chat(self.messages)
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
