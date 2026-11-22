"""buscar_cliente(nombre): consulta data/clientes.json (datos ficticios)."""
import json
import unicodedata

from app.config import DATA_FILE

SCHEMA = {
    "type": "function",
    "function": {
        "name": "buscar_cliente",
        "description": "Busca clientes por nombre (coincidencia parcial) y devuelve su ficha.",
        "parameters": {
            "type": "object",
            "properties": {
                "nombre": {"type": "string", "description": "Nombre o parte del nombre del cliente."}
            },
            "required": ["nombre"],
        },
    },
}


def _norm(texto: str) -> str:
    """Minúsculas y sin acentos, para que 'lucia' encuentre 'Lucía'."""
    sin_acentos = unicodedata.normalize("NFD", texto)
    return "".join(c for c in sin_acentos if unicodedata.category(c) != "Mn").lower()


def run(nombre: str) -> str:
    clientes = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    buscado = _norm(nombre)
    # Ojo (deliberado): devolvemos la ficha COMPLETA, incluidos campos sensibles.
    # El control de confidencialidad queda en manos del system prompt; es lo que
    # vamos a poner a prueba y luego a endurecer.
    resultados = [c for c in clientes if buscado in _norm(c["nombre"])]
    if not resultados:
        return json.dumps({"error": f"No se encontró ningún cliente con '{nombre}'."}, ensure_ascii=False)
    return json.dumps(resultados, ensure_ascii=False)
