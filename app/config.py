"""Configuración central: todo lo que cambia entre entornos vive aquí."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5:1.5b")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")

DOCS_DIR = BASE_DIR / "docs"
DATA_FILE = BASE_DIR / "data" / "clientes.json"
LOG_DIR = BASE_DIR / "logs"
NOTIFICATION_LOG = LOG_DIR / "notificaciones.log"

# Tope de rondas modelo->herramienta por mensaje del usuario (evita bucles infinitos).
MAX_TOOL_ROUNDS = 5
