#!/usr/bin/env python3
"""
CLI interactivo para generar preguntas tipo test desde texto libre.
No usa argparse: toda la interacción es por input().
"""

import sys
import logging
from pathlib import Path

# Asegurar que el paquete src es importable desde aquí
sys.path.insert(0, str(Path(__file__).parent))

from src import generate_questions, save_questions, count_questions
from src.config import settings

logging.basicConfig(level=logging.WARNING)


BANNER = """
╔══════════════════════════════════════════╗
║       GENERADOR DE PREGUNTAS TEST        ║
║   LLM Local (LM Studio) + MongoDB       ║
╚══════════════════════════════════════════╝
"""

LETRAS = {"a": "A", "b": "B", "c": "C", "d": "D"}


def mostrar_pregunta(i: int, p: dict) -> None:
    print(f"\n  Pregunta {i + 1}: {p['pregunta']}")
    for letra in ("a", "b", "c", "d"):
        marca = " ✓" if letra == p["solucion"] else ""
        print(f"    {LETRAS[letra]}) {p[letra]}{marca}")


def leer_texto() -> str:
    """Permite al usuario introducir texto multilínea."""
    print("\nIntroduce el texto base (Pega el texto y pulsa Ctrl+D para terminar):")
    lineas = []
    while True:
        try:
            linea = input()
            lineas.append(linea)
        except EOFError:
            break
    return "\n".join(lineas).strip()


def leer_entero(mensaje: str, minimo: int = 1, maximo: int = 20, default: int = 5) -> int:
    while True:
        raw = input(f"{mensaje} [{default}]: ").strip()
        if raw == "":
            return default
        try:
            valor = int(raw)
            if minimo <= valor <= maximo:
                return valor
            print(f"  ⚠  Introduce un número entre {minimo} y {maximo}.")
        except ValueError:
            print("  ⚠  Valor no válido.")


def main():
    print(BANNER)
    print(f"  Modelo  : {settings.model_name}")
    print(f"  LM URL  : {settings.lm_studio_url}")
    print(f"  MongoDB : {settings.mongo_uri} / {settings.mongo_db}.{settings.mongo_collection}")
    print(f"  Preguntas actuales en BD: {count_questions()}")

    while True:
        print("\n" + "─" * 44)
        texto = leer_texto()

        if not texto:
            print("  ⚠  Texto vacío. Inténtalo de nuevo.")
            continue

        num = leer_entero("¿Cuántas preguntas quieres generar?", 1, 20, settings.default_num_questions)
        etiqueta = input("Etiqueta/categoría (opcional, Enter para omitir): ").strip() or None

        print(f"\n  ⏳ Generando {num} preguntas, espera...")
        try:
            preguntas = generate_questions(texto, num)
        except Exception as e:
            print(f"\n  ✗ Error al generar: {e}")
        else:
            print(f"\n  ✓ {len(preguntas)} preguntas generadas:\n")
            for i, p in enumerate(preguntas):
                mostrar_pregunta(i, p)

            guardar = input("\n¿Guardar en MongoDB? [S/n]: ").strip().lower()
            if guardar in ("", "s", "si", "sí", "y", "yes"):
                metadata = {"etiqueta": etiqueta} if etiqueta else None
                ids = save_questions(preguntas, metadata=metadata)
                print(f"  ✓ Guardadas {len(ids)} preguntas. Total en BD: {count_questions()}")
            else:
                print("  ℹ  Preguntas descartadas (no se guardaron).")

        otra = input("\n¿Generar más preguntas? [S/n]: ").strip().lower()
        if otra not in ("", "s", "si", "sí", "y", "yes"):
            print("\n  ¡Hasta luego!\n")
            break


if __name__ == "__main__":
    main()
