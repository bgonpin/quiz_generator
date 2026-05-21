"""
Capa de acceso a MongoDB para las preguntas generadas.
"""

import logging
from datetime import datetime, timezone
from pymongo import MongoClient
from pymongo.collection import Collection
from .config import settings

logger = logging.getLogger(__name__)


def get_collection() -> Collection:
    """Devuelve la colección de MongoDB configurada."""
    client = MongoClient(settings.mongo_uri)
    db = client[settings.mongo_db]
    return db[settings.mongo_collection]


def save_questions(preguntas: list[dict], metadata: dict | None = None) -> list[str]:
    """
    Guarda una lista de preguntas en MongoDB.

    Cada documento tendrá los campos:
      pregunta, a, b, c, d, solucion, created_at, [metadata]

    Devuelve la lista de IDs insertados (como strings).
    """
    if not preguntas:
        return []

    collection = get_collection()
    ahora = datetime.now(timezone.utc)

    documentos = []
    for p in preguntas:
        doc = {
            "pregunta":  p["pregunta"],
            "a":         p["a"],
            "b":         p["b"],
            "c":         p["c"],
            "d":         p["d"],
            "solucion":  p["solucion"],
            "created_at": ahora,
        }
        if metadata:
            doc["metadata"] = metadata
        documentos.append(doc)

    result = collection.insert_many(documentos)
    ids = [str(oid) for oid in result.inserted_ids]
    logger.info(f"{len(ids)} preguntas guardadas en MongoDB (colección: {settings.mongo_collection})")
    return ids


def get_all_questions(limit: int = 100) -> list[dict]:
    """Recupera preguntas de MongoDB (para verificación/debug)."""
    collection = get_collection()
    docs = list(collection.find({}, {"_id": 0}).sort("created_at", -1).limit(limit))
    return docs


def count_questions() -> int:
    """Devuelve el total de preguntas almacenadas."""
    return get_collection().count_documents({})


def get_random_questions(limit: int = 10, tag: str | None = None) -> list[dict]:
    """Obtiene una muestra aleatoria de preguntas usando el pipeline $sample de MongoDB."""
    collection = get_collection()
    pipeline = []
    
    if tag:
        pipeline.append({"$match": {"metadata.etiqueta": tag}})
        
    pipeline.append({"$sample": {"size": limit}})
    pipeline.append({"$project": {"_id": 0}})
    
    docs = list(collection.aggregate(pipeline))
    return docs
