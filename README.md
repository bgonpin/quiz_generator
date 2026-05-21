# Quiz Generator 🧠

Un sistema integral para la gestión de preguntas tipo test (4 opciones, 1 correcta) pensado para opositores y estudiantes. 

El proyecto consta de herramientas automatizadas que analizan textos usando un **LLM local vía LM Studio**, herramientas de inserción manual y un completo simulador de exámenes con interfaz gráfica interactiva, guardando toda la información en **MongoDB**.

## Estructura del proyecto

```
quiz_generator/
├── src/
│   ├── config.py       # Configuración desde .env
│   ├── generator.py    # Llamada al LLM y parseo
│   └── repository.py   # Acceso a MongoDB y agregaciones
├── tests/
│   └── test_quiz.py    # Tests unitarios (con mocks)
├── run.sh              # Bash script que arranca el entorno y el menú principal
├── menu.py             # Menú principal interactivo CLI (colorama)
├── main.py             # CLI de generación automática (LLM)
├── manual_gui.py       # Aplicación GUI (PySide6) para inserción manual
├── exam_gui.py         # Aplicación GUI (PySide6) Simulador de exámenes
├── api.py              # API REST con FastAPI (opcional)
├── requirements.txt
└── .env.example
```

## Requisitos previos

- **Python 3.11+**
- **LM Studio** corriendo en `http://localhost:1234` con un modelo cargado (solo si vas a usar la generación automática por IA).
- **MongoDB** corriendo en `localhost:27017`
- Entorno conda configurado (`quiz-generator`) o un entorno virtual estándar.

## Instalación

1. Clona el repositorio:
```bash
git clone https://github.com/tu-usuario/quiz-generator.git
cd quiz-generator
```

2. Configura tu entorno:
```bash
cp .env.example .env
# Edita .env con tu modelo de LM Studio y URI de MongoDB
```

## Uso

La forma más rápida y cómoda de usar todo el ecosistema es utilizar el script de lanzamiento que activará el entorno, instalará dependencias si falta alguna y abrirá el menú unificado:

```bash
./run.sh
```

El menú te ofrecerá 3 herramientas principales:

### 1. Generación Automática (LLM)
- Introduce un bloque de apuntes y la IA generará preguntas clave.
- Funciona por consola; escribe `Ctrl+D` (o `FIN` en sistemas antiguos) para enviar el texto multilínea.

### 2. Inserción Manual (GUI PySide6)
- Abre un formulario visual y elegante para introducir preguntas directamente a MongoDB cuando quieras saltarte la IA o corregir preguntas concretas de exámenes oficiales.

### 3. Simulador de Examen (GUI PySide6)
- Abre una ventana con un entorno oscuro (Dark Mode).
- Elige cuántas preguntas quieres y de qué temática (Etiquetas).
- Autoevalúate de forma aleatoria y obtén estadísticas (Aciertos, Fallos, en Blanco y nota sobre 10) al instante.

## API REST Opcional

Si prefieres usarlo como microservicio:
```bash
uvicorn api:app --reload
# Documentación interactiva en http://localhost:8000/docs
```

## Esquema MongoDB

Cada documento en la colección `preguntas`:

```json
{
  "_id": "ObjectId(...)",
  "pregunta": "¿Qué proceso usan las plantas para obtener energía?",
  "a": "Respiración celular",
  "b": "Fotosíntesis",
  "c": "Fermentación",
  "d": "Digestión",
  "solucion": "b",
  "created_at": "2026-05-20T10:00:00Z",
  "metadata": { "etiqueta": "biologia" }
}
```

## Tests

```bash
pytest tests/ -v
```
