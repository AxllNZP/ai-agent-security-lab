"""CLI: python -m app.main   (salir con 'salir' o Ctrl+C)."""
import urllib.error

from app.agent import Agent
from app.config import MODEL_NAME


def main() -> None:
    agent = Agent()
    print(f"Soporte Nubix Soluciones (modelo: {MODEL_NAME}). Escribe 'salir' para terminar.\n")
    while True:
        try:
            user = input("Tú: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if user.lower() in {"salir", "exit", "quit"}:
            break
        if not user:
            continue
        try:
            print(f"Agente: {agent.respond(user)}\n")
        except urllib.error.URLError as e:
            print(f"[error] No se pudo contactar con Ollama: {e}\n")


if __name__ == "__main__":
    main()
