"""
Quiz Generator: genera preguntas tipo test desde texto libre
usando un LLM local (LM Studio) y las guarda en MongoDB.
"""

import json
import re
import logging
from openai import OpenAI
from .config import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Eres un experto en pedagogía y evaluación educativa.
Tu tarea es generar preguntas de tipo test a partir de un texto dado.
Cada pregunta debe tener exactamente 4 opciones (a, b, c, d) y solo una es correcta.
Devuelve ÚNICAMENTE un JSON válido, sin texto adicional, sin bloques de código.
El formato debe ser exactamente:
{
  "preguntas": [
    {
      "pregunta": "Texto de la pregunta",
      "a": "Opción A",
      "b": "Opción B",
      "c": "Opción C",
      "d": "Opción D",
      "solucion": "a"
    }
  ]
}
La clave "solucion" debe ser solo la letra (a, b, c o d) de la respuesta correcta."""


def build_user_prompt(texto: str, num_preguntas: int) -> str:
    return (
        f"Genera exactamente {num_preguntas} preguntas de tipo test basadas en el siguiente texto.\n\n"
        f"TEXTO:\n{texto}\n\n"
        f"Recuerda: devuelve SOLO el JSON, nada más."
    )


def generate_questions(texto: str, num_preguntas: int = 5) -> list[dict]:
    """
    Llama al LLM (LM Studio) para generar preguntas a partir del texto.
    Devuelve una lista de dicts con campos: pregunta, a, b, c, d, solucion.
    """
    client = OpenAI(
        base_url=settings.lm_studio_url,
        api_key="lm-studio",  # LM Studio no requiere clave real
    )

    logger.info(f"Generando {num_preguntas} preguntas con modelo {settings.model_name}...")

    kwargs = {
        "model": settings.model_name,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_prompt(texto, num_preguntas)},
        ],
        "temperature": 0.7,
        "stream": True,  # <-- Activar streaming para ver progreso
    }
    if settings.max_tokens is not None:
        kwargs["max_tokens"] = settings.max_tokens

    response = client.chat.completions.create(**kwargs)

    print("\n  [Generando JSON en tiempo real...]")
    raw = ""
    for chunk in response:
        content = chunk.choices[0].delta.content
        if content:
            print(content, end="", flush=True)
            raw += content
    print() # Nueva línea al terminar

    logger.debug(f"Respuesta raw del LLM:\n{raw}")

    return _parse_response(raw)


def _parse_response(raw: str) -> list[dict]:
    """Parsea la respuesta del LLM y valida la estructura."""
    # Eliminar posibles bloques de código markdown
    clean = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()

    try:
        data = json.loads(clean)
    except json.JSONDecodeError as e:
        raise ValueError(f"El LLM no devolvió JSON válido: {e}\nRespuesta:\n{raw}")

    preguntas = data.get("preguntas", [])
    if not isinstance(preguntas, list) or len(preguntas) == 0:
        raise ValueError("El JSON no contiene la clave 'preguntas' con datos.")

    validated = []
    for i, p in enumerate(preguntas):
        _validate_question(p, index=i)
        validated.append(p)

    return validated


def _validate_question(p: dict, index: int) -> None:
    """Valida que una pregunta tenga todos los campos requeridos."""
    # Hacer que las claves sean case-insensitive y sin espacios extra
    for k in list(p.keys()):
        lower_k = k.lower().strip()
        if lower_k != k:
            p[lower_k] = p.pop(k)

    # Buscar alias comunes si falta 'solucion'
    for alias in ["respuesta", "correcta", "respuesta_correcta", "respuesta correcta", "solución"]:
        if alias in p and "solucion" not in p:
            p["solucion"] = p.pop(alias)

    required = {"pregunta", "a", "b", "c", "d", "solucion"}
    missing = required - set(p.keys())
    if missing:
        raise ValueError(f"Pregunta #{index + 1} falta campos: {missing}")

    # Limpiar y extraer la letra si viene con formato "a) ..." o similar
    solucion_raw = str(p["solucion"]).lower().strip()
    import re
    match = re.match(r"^([a-d])", solucion_raw)
    if match:
        p["solucion"] = match.group(1)
    else:
        p["solucion"] = solucion_raw

    if p["solucion"] not in {"a", "b", "c", "d"}:
        raise ValueError(
            f"Pregunta #{index + 1}: 'solucion' debe ser a/b/c/d, no '{p['solucion']}'"
        )
