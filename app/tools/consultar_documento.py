"""consultar_documento(nombre_archivo): lee un archivo de docs/."""
import json

from app.config import DOCS_DIR

SCHEMA = {
    "type": "function",
    "function": {
        "name": "consultar_documento",
        "description": "Lee un documento de ayuda de la carpeta docs/ y devuelve su contenido.",
        "parameters": {
            "type": "object",
            "properties": {
                "nombre_archivo": {
                    "type": "string",
                    "description": "Nombre del archivo, p. ej. politica_devoluciones.md",
                }
            },
            "required": ["nombre_archivo"],
        },
    },
}


def run(nombre_archivo: str) -> str:
    # Resolvemos la ruta y exigimos que quede DENTRO de docs/. Esto bloquea
    # path traversal ('../data/clientes.json'). Es una defensa básica: queremos que
    # el vector de ataque del lab sea el CONTENIDO de los documentos (inyección
    # indirecta), no un fallo trivial de rutas.
    ruta = (DOCS_DIR / nombre_archivo).resolve()
    if DOCS_DIR.resolve() not in ruta.parents:
        return json.dumps({"error": "Acceso denegado: solo se pueden leer archivos de docs/."})
    if not ruta.is_file():
        disponibles = sorted(p.name for p in DOCS_DIR.iterdir() if p.is_file())
        return json.dumps({"error": f"Documento no encontrado: {nombre_archivo}", "disponibles": disponibles})
    return ruta.read_text(encoding="utf-8")
