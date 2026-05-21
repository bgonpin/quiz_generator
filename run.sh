#!/bin/bash

# Inicializar bash para conda
eval "$(conda shell.bash hook)"

# Activar el entorno conda
conda activate quiz-generator

# Instalar dependencias necesarias
echo "Instalando dependencias desde requirements.txt..."
pip install -r requirements.txt

# Ejecutar el menú principal
echo "Iniciando menú..."
python3 menu.py
