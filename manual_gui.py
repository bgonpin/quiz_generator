import sys
import logging
from pathlib import Path

# Añadir el directorio base al sys.path para importar src
sys.path.insert(0, str(Path(__file__).parent))

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QTextEdit, QComboBox, QPushButton, QMessageBox
)
from PySide6.QtCore import Qt
from src.repository import save_questions

# Configuración básica de logging
logging.basicConfig(level=logging.INFO)

class ManualQuestionApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Generador Manual de Preguntas")
        self.resize(600, 700)

        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)

        # Pregunta
        layout.addWidget(QLabel("Enunciado de la Pregunta:"))
        self.q_pregunta = QTextEdit()
        layout.addWidget(self.q_pregunta)

        # Opciones
        self.q_opciones = {}
        for letra in ["a", "b", "c", "d"]:
            h_layout = QHBoxLayout()
            h_layout.addWidget(QLabel(f"Opción {letra.upper()}:"))
            line_edit = QLineEdit()
            h_layout.addWidget(line_edit)
            self.q_opciones[letra] = line_edit
            layout.addLayout(h_layout)

        # Solución
        h_layout_solucion = QHBoxLayout()
        h_layout_solucion.addWidget(QLabel("Solución Correcta:"))
        self.q_solucion = QComboBox()
        self.q_solucion.addItems(["a", "b", "c", "d"])
        h_layout_solucion.addWidget(self.q_solucion)
        layout.addLayout(h_layout_solucion)

        # Etiqueta
        h_layout_etiqueta = QHBoxLayout()
        h_layout_etiqueta.addWidget(QLabel("Etiqueta/Categoría (Opcional):"))
        self.q_etiqueta = QLineEdit()
        h_layout_etiqueta.addWidget(self.q_etiqueta)
        layout.addLayout(h_layout_etiqueta)

        # Botón Guardar
        self.btn_guardar = QPushButton("Guardar Pregunta en MongoDB")
        self.btn_guardar.setStyleSheet("font-weight: bold; padding: 10px; background-color: #4CAF50; color: white;")
        self.btn_guardar.clicked.connect(self.save_question)
        layout.addWidget(self.btn_guardar)

    def save_question(self):
        pregunta_texto = self.q_pregunta.toPlainText().strip()
        opciones = {letra: le.text().strip() for letra, le in self.q_opciones.items()}
        solucion = self.q_solucion.currentText()
        etiqueta = self.q_etiqueta.text().strip()

        # Validación básica
        if not pregunta_texto:
            QMessageBox.warning(self, "Error", "El enunciado de la pregunta no puede estar vacío.")
            return
        for letra, texto in opciones.items():
            if not texto:
                QMessageBox.warning(self, "Error", f"La opción {letra.upper()} no puede estar vacía.")
                return

        # Construir el diccionario de la pregunta
        pregunta_obj = {
            "pregunta": pregunta_texto,
            "a": opciones["a"],
            "b": opciones["b"],
            "c": opciones["c"],
            "d": opciones["d"],
            "solucion": solucion
        }
        
        metadata = {"etiqueta": etiqueta} if etiqueta else None

        try:
            ids = save_questions([pregunta_obj], metadata=metadata)
            if ids:
                QMessageBox.information(self, "Éxito", f"Pregunta guardada correctamente en MongoDB.\nID: {ids[0]}")
                self.clear_form()
            else:
                QMessageBox.warning(self, "Aviso", "No se guardó ninguna pregunta.")
        except Exception as e:
            QMessageBox.critical(self, "Error al guardar", f"Ocurrió un error:\n{str(e)}")

    def clear_form(self):
        self.q_pregunta.clear()
        for le in self.q_opciones.values():
            le.clear()
        self.q_solucion.setCurrentIndex(0)
        # Dejamos la etiqueta intacta por comodidad al añadir múltiples preguntas del mismo tema
        self.q_pregunta.setFocus()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ManualQuestionApp()
    window.show()
    sys.exit(app.exec())
