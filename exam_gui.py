import sys
import logging
from pathlib import Path

# Añadir el directorio base al sys.path para importar src
sys.path.insert(0, str(Path(__file__).parent))

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QRadioButton, QPushButton, QMessageBox,
    QStackedWidget, QSpinBox, QButtonGroup, QFrame
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from src.repository import get_random_questions, count_questions

logging.basicConfig(level=logging.INFO)

DARK_THEME = """
QWidget {
    background-color: #121212;
    color: #E0E0E0;
    font-family: "Segoe UI", Arial, sans-serif;
}
QLabel {
    color: #E0E0E0;
}
QSpinBox, QLineEdit {
    background-color: #1E1E1E;
    color: #FFFFFF;
    border: 1px solid #333333;
    padding: 8px;
    border-radius: 6px;
}
QPushButton {
    background-color: #2D2D2D;
    color: #FFFFFF;
    border: 1px solid #3A3A3A;
    padding: 8px 16px;
    border-radius: 6px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #3D3D3D;
    border: 1px solid #555555;
}
QPushButton:pressed {
    background-color: #1A1A1A;
}
QRadioButton {
    font-size: 14px;
    padding: 8px;
    border-radius: 6px;
}
QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border-radius: 10px;
    border: 2px solid #555555;
    background-color: #1E1E1E;
}
QRadioButton::indicator:checked {
    background-color: #3A86FF;
    border: 2px solid #3A86FF;
}
QRadioButton:hover {
    background-color: #1E1E1E;
}
"""

class ExamApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simulador de Exámenes")
        self.resize(800, 600)

        # Variables de estado del examen
        self.questions = []
        self.current_idx = 0
        self.answers = [] # Lista para guardar lo que responde el usuario ('a', 'b', 'c', 'd' o None)

        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)

        self.init_start_screen()
        self.init_exam_screen()
        self.init_results_screen()

    def init_start_screen(self):
        self.screen_start = QWidget()
        layout = QVBoxLayout(self.screen_start)
        layout.setAlignment(Qt.AlignCenter)

        title = QLabel("Simulador de Examen")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        info = QLabel(f"Preguntas totales en Base de Datos: {count_questions()}")
        info.setAlignment(Qt.AlignCenter)
        info.setStyleSheet("color: #AAAAAA; margin-bottom: 30px;")
        layout.addWidget(info)

        # Configuración del test
        form_layout = QHBoxLayout()
        form_layout.addWidget(QLabel("Número de preguntas:"))
        self.num_spinbox = QSpinBox()
        self.num_spinbox.setRange(1, 1000)
        self.num_spinbox.setValue(10)
        form_layout.addWidget(self.num_spinbox)

        form_layout.addWidget(QLabel("Etiqueta (Opcional):"))
        self.tag_input = QLineEdit()
        form_layout.addWidget(self.tag_input)
        
        layout.addLayout(form_layout)

        start_btn = QPushButton("Comenzar Examen")
        start_btn.setMinimumHeight(50)
        start_btn.setStyleSheet("font-size: 16px; font-weight: bold; background-color: #3A86FF; color: white; border: none;")
        start_btn.clicked.connect(self.start_exam)
        layout.addWidget(start_btn)

        self.stacked_widget.addWidget(self.screen_start)

    def init_exam_screen(self):
        self.screen_exam = QWidget()
        layout = QVBoxLayout(self.screen_exam)

        # Cabecera
        self.lbl_progress = QLabel("Pregunta 1 de N")
        self.lbl_progress.setFont(QFont("Arial", 14, QFont.Bold))
        self.lbl_progress.setStyleSheet("color: #3A86FF;")
        layout.addWidget(self.lbl_progress)

        # Pregunta
        self.lbl_question = QLabel("Texto de la pregunta")
        self.lbl_question.setWordWrap(True)
        self.lbl_question.setFont(QFont("Arial", 14))
        self.lbl_question.setMinimumHeight(150)
        self.lbl_question.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.lbl_question.setStyleSheet("background-color: #1E1E1E; color: #FFFFFF; padding: 20px; border-radius: 8px; border: 1px solid #333333;")
        layout.addWidget(self.lbl_question)

        # Opciones
        self.btn_group = QButtonGroup(self)
        self.radio_btns = {}
        for letra in ["a", "b", "c", "d"]:
            rb = QRadioButton(f"Opción {letra}")
            rb.setFont(QFont("Arial", 12))
            self.radio_btns[letra] = rb
            self.btn_group.addButton(rb)
            layout.addWidget(rb)

        # Botones de navegación
        nav_layout = QHBoxLayout()
        
        # Botón para limpiar selección (dejar en blanco)
        self.btn_clear = QPushButton("Borrar Selección")
        self.btn_clear.clicked.connect(self.clear_selection)
        nav_layout.addWidget(self.btn_clear)

        nav_layout.addStretch()

        self.btn_next = QPushButton("Siguiente Pregunta")
        self.btn_next.setMinimumHeight(40)
        self.btn_next.setMinimumWidth(200)
        self.btn_next.setStyleSheet("font-weight: bold; background-color: #3A86FF; color: white; border: none;")
        self.btn_next.clicked.connect(self.next_question)
        nav_layout.addWidget(self.btn_next)
        
        layout.addLayout(nav_layout)
        self.stacked_widget.addWidget(self.screen_exam)

    def init_results_screen(self):
        self.screen_results = QWidget()
        layout = QVBoxLayout(self.screen_results)
        layout.setAlignment(Qt.AlignCenter)

        title = QLabel("Resultados del Examen")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        self.lbl_stats = QLabel("Aciertos: 0\nFallos: 0\nEn Blanco: 0")
        self.lbl_stats.setFont(QFont("Arial", 16))
        self.lbl_stats.setAlignment(Qt.AlignCenter)
        self.lbl_stats.setStyleSheet("line-height: 1.5; background-color: #1E1E1E; padding: 20px; border-radius: 8px; border: 1px solid #333333;")
        layout.addWidget(self.lbl_stats)

        self.lbl_score = QLabel("Nota: 0.00 / 10")
        self.lbl_score.setFont(QFont("Arial", 22, QFont.Bold))
        self.lbl_score.setAlignment(Qt.AlignCenter)
        self.lbl_score.setStyleSheet("color: #06D6A0; margin-top: 20px; margin-bottom: 20px;")
        layout.addWidget(self.lbl_score)

        return_btn = QPushButton("Volver al Inicio")
        return_btn.setMinimumHeight(50)
        return_btn.setStyleSheet("font-weight: bold; background-color: #2D2D2D; color: white; border: 1px solid #555555;")
        return_btn.clicked.connect(self.reset_to_start)
        layout.addWidget(return_btn)

        self.stacked_widget.addWidget(self.screen_results)

    def start_exam(self):
        limit = self.num_spinbox.value()
        tag = self.tag_input.text().strip() or None

        self.questions = get_random_questions(limit=limit, tag=tag)
        if not self.questions:
            QMessageBox.warning(self, "Aviso", "No se han encontrado preguntas con esos criterios.")
            return

        self.current_idx = 0
        self.answers = [None] * len(self.questions)
        self.show_question(0)
        self.stacked_widget.setCurrentWidget(self.screen_exam)

    def show_question(self, idx: int):
        q = self.questions[idx]
        self.lbl_progress.setText(f"Pregunta {idx + 1} de {len(self.questions)}")
        self.lbl_question.setText(q["pregunta"])

        # Asignar texto a los radio buttons
        for letra in ["a", "b", "c", "d"]:
            self.radio_btns[letra].setText(f"{letra.upper()}) {q[letra]}")
        
        # Limpiar selección actual (para que esté en blanco al mostrar)
        self.clear_selection()
        
        # Cambiar el texto del botón si es la última pregunta
        if idx == len(self.questions) - 1:
            self.btn_next.setText("Finalizar Examen")
            self.btn_next.setStyleSheet("font-weight: bold; background-color: #EF476F; color: white; border: none;")
        else:
            self.btn_next.setText("Siguiente Pregunta")
            self.btn_next.setStyleSheet("font-weight: bold; background-color: #3A86FF; color: white; border: none;")

    def clear_selection(self):
        # QButtonGroup excluye la posibilidad de deseleccionar fácilmente en algunas versiones
        # Para lograrlo deshabilitamos la exclusividad temporalmente
        self.btn_group.setExclusive(False)
        for btn in self.radio_btns.values():
            btn.setChecked(False)
        self.btn_group.setExclusive(True)

    def next_question(self):
        # Guardar respuesta
        selected = None
        for letra, btn in self.radio_btns.items():
            if btn.isChecked():
                selected = letra
                break
        
        self.answers[self.current_idx] = selected

        # Avanzar o finalizar
        if self.current_idx < len(self.questions) - 1:
            self.current_idx += 1
            self.show_question(self.current_idx)
        else:
            self.show_results()

    def show_results(self):
        aciertos = 0
        fallos = 0
        en_blanco = 0

        for i, q in enumerate(self.questions):
            ans = self.answers[i]
            if ans is None:
                en_blanco += 1
            elif ans == q["solucion"]:
                aciertos += 1
            else:
                fallos += 1

        total = len(self.questions)
        # Sistema de puntuación clásico (ej. acierto suma 1, fallo resta 0.33, pero aquí lo simplificamos a escala 10)
        # Nota sobre 10 puramente proporcional a los aciertos:
        nota = (aciertos / total) * 10.0

        self.lbl_stats.setText(
            f"Aciertos: {aciertos}  ({(aciertos/total)*100:.1f}%)\n"
            f"Fallos: {fallos}  ({(fallos/total)*100:.1f}%)\n"
            f"En Blanco: {en_blanco}  ({(en_blanco/total)*100:.1f}%)"
        )
        self.lbl_score.setText(f"Nota: {nota:.2f} / 10")
        
        # Color rojo si suspende, verde si aprueba
        if nota < 5.0:
            self.lbl_score.setStyleSheet("color: #EF476F; margin-top: 20px; margin-bottom: 20px;")
        else:
            self.lbl_score.setStyleSheet("color: #06D6A0; margin-top: 20px; margin-bottom: 20px;")

        self.stacked_widget.setCurrentWidget(self.screen_results)

    def reset_to_start(self):
        self.stacked_widget.setCurrentWidget(self.screen_start)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(DARK_THEME)
    window = ExamApp()
    window.show()
    sys.exit(app.exec())
