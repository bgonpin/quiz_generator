"""
Tests unitarios para el generador de preguntas.
Usan mocks para no depender de LM Studio ni MongoDB reales.
"""

import json
import pytest
from unittest.mock import patch, MagicMock


# ── Helpers ───────────────────────────────────────────────────────────────────

def make_valid_response(n: int = 3) -> str:
    preguntas = []
    for i in range(n):
        sol = ["a", "b", "c", "d"][i % 4]
        preguntas.append({
            "pregunta": f"¿Pregunta de ejemplo número {i + 1}?",
            "a": "Opción A",
            "b": "Opción B",
            "c": "Opción C",
            "d": "Opción D",
            "solucion": sol,
        })
    return json.dumps({"preguntas": preguntas})


# ── Tests de _parse_response ──────────────────────────────────────────────────

def test_parse_response_valida():
    from src.generator import _parse_response
    raw = make_valid_response(3)
    result = _parse_response(raw)
    assert len(result) == 3
    for p in result:
        assert set(p.keys()) >= {"pregunta", "a", "b", "c", "d", "solucion"}
        assert p["solucion"] in {"a", "b", "c", "d"}


def test_parse_response_con_markdown():
    """El parser debe eliminar bloques ```json``` antes de parsear."""
    from src.generator import _parse_response
    raw = f"```json\n{make_valid_response(2)}\n```"
    result = _parse_response(raw)
    assert len(result) == 2


def test_parse_response_json_invalido():
    from src.generator import _parse_response
    with pytest.raises(ValueError, match="JSON válido"):
        _parse_response("esto no es json")


def test_parse_response_sin_preguntas_key():
    from src.generator import _parse_response
    with pytest.raises(ValueError, match="'preguntas'"):
        _parse_response(json.dumps({"data": []}))


def test_parse_response_solucion_invalida():
    from src.generator import _parse_response
    data = {"preguntas": [{
        "pregunta": "¿Qué?",
        "a": "X", "b": "Y", "c": "Z", "d": "W",
        "solucion": "e",  # inválida
    }]}
    with pytest.raises(ValueError, match="solucion"):
        _parse_response(json.dumps(data))


def test_parse_response_campo_faltante():
    from src.generator import _parse_response
    data = {"preguntas": [{
        "pregunta": "¿Qué?",
        "a": "X", "b": "Y",
        # falta c, d, solucion
    }]}
    with pytest.raises(ValueError, match="falta campos"):
        _parse_response(json.dumps(data))


# ── Tests de generate_questions (con mock de OpenAI) ─────────────────────────

def test_generate_questions_mock():
    """Verifica que generate_questions parsea bien la respuesta del LLM."""
    from src.generator import generate_questions

    fake_delta = MagicMock()
    fake_delta.content = make_valid_response(5)
    fake_choice = MagicMock()
    fake_choice.delta = fake_delta
    fake_chunk = MagicMock()
    fake_chunk.choices = [fake_choice]

    with patch("src.generator.OpenAI") as MockClient:
        instance = MockClient.return_value
        instance.chat.completions.create.return_value = [fake_chunk]

        result = generate_questions("Texto de prueba para el test.", num_preguntas=5)

    assert len(result) == 5
    assert all(p["solucion"] in {"a", "b", "c", "d"} for p in result)


def test_generate_questions_llm_error():
    """Si el LLM lanza excepción, se propaga."""
    from src.generator import generate_questions

    with patch("src.generator.OpenAI") as MockClient:
        instance = MockClient.return_value
        instance.chat.completions.create.side_effect = ConnectionError("LM Studio no disponible")

        with pytest.raises(ConnectionError):
            generate_questions("Texto", num_preguntas=3)


# ── Tests de repository (con mock de pymongo) ─────────────────────────────────

def test_save_questions_mock():
    """Verifica que save_questions llama a insert_many correctamente."""
    from src.repository import save_questions
    from bson import ObjectId

    preguntas = json.loads(make_valid_response(3))["preguntas"]
    fake_ids = [ObjectId() for _ in preguntas]

    mock_result = MagicMock()
    mock_result.inserted_ids = fake_ids

    mock_collection = MagicMock()
    mock_collection.insert_many.return_value = mock_result

    with patch("src.repository.get_collection", return_value=mock_collection):
        ids = save_questions(preguntas)

    assert len(ids) == 3
    assert all(isinstance(i, str) for i in ids)
    mock_collection.insert_many.assert_called_once()


def test_save_questions_lista_vacia():
    """Con lista vacía no se llama a MongoDB."""
    from src.repository import save_questions
    with patch("src.repository.get_collection") as mock_col:
        ids = save_questions([])
    assert ids == []
    mock_col.assert_not_called()


def test_save_questions_incluye_metadata():
    """El documento guardado debe incluir el campo metadata si se proporciona."""
    from src.repository import save_questions
    from bson import ObjectId

    preguntas = json.loads(make_valid_response(1))["preguntas"]
    mock_result = MagicMock()
    mock_result.inserted_ids = [ObjectId()]
    mock_collection = MagicMock()
    mock_collection.insert_many.return_value = mock_result

    with patch("src.repository.get_collection", return_value=mock_collection):
        save_questions(preguntas, metadata={"etiqueta": "historia"})

    call_args = mock_collection.insert_many.call_args[0][0]
    assert call_args[0]["metadata"] == {"etiqueta": "historia"}
