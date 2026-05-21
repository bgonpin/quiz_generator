"""
API REST para el generador de preguntas tipo test.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from src import generate_questions, save_questions, get_all_questions, count_questions
from src.config import settings
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(name)s | %(message)s")

app = FastAPI(
    title="Quiz Generator API",
    description="Genera preguntas tipo test desde texto usando un LLM local y las guarda en MongoDB.",
    version="1.0.0",
)


# ── Schemas ──────────────────────────────────────────────────────────────────

class GenerateRequest(BaseModel):
    texto: str = Field(..., min_length=50, description="Texto base para generar preguntas")
    num_preguntas: int = Field(default=5, ge=1, le=20, description="Número de preguntas a generar")
    etiqueta: str | None = Field(default=None, description="Etiqueta opcional para categorizar las preguntas")


class GenerateResponse(BaseModel):
    ids_insertados: list[str]
    num_preguntas: int
    message: str


class QuestionOut(BaseModel):
    pregunta: str
    a: str
    b: str
    c: str
    d: str
    solucion: str


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/", tags=["Info"])
def root():
    return {
        "service": "Quiz Generator API",
        "status": "running",
        "mongo_db": settings.mongo_db,
        "modelo_llm": settings.model_name,
    }


@app.post("/generate", response_model=GenerateResponse, tags=["Quiz"])
def generate(req: GenerateRequest):
    """
    Genera preguntas tipo test a partir del texto proporcionado
    y las guarda en MongoDB.
    """
    try:
        preguntas = generate_questions(req.texto, req.num_preguntas)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al llamar al LLM: {e}")

    metadata = {"etiqueta": req.etiqueta} if req.etiqueta else None

    try:
        ids = save_questions(preguntas, metadata=metadata)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al guardar en MongoDB: {e}")

    return GenerateResponse(
        ids_insertados=ids,
        num_preguntas=len(ids),
        message=f"{len(ids)} preguntas generadas y guardadas correctamente.",
    )


@app.get("/questions", response_model=list[QuestionOut], tags=["Quiz"])
def list_questions(limit: int = 50):
    """Devuelve las últimas preguntas almacenadas en MongoDB."""
    try:
        return get_all_questions(limit=limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/questions/count", tags=["Quiz"])
def total_questions():
    """Devuelve el número total de preguntas en la base de datos."""
    try:
        return {"total": count_questions()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
