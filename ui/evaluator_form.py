from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout
from PySide6.QtGui import QFont
from core.database import SessionLocal, DBManager

class EvaluatorForm(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Datos del Evaluado")
        self.setMinimumSize(600, 400)

        layout = QVBoxLayout()
        layout.setSpacing(20)

        title = QLabel("Ingrese los datos del evaluado")
        title.setFont(QFont("Segoe UI", 20))
        layout.addWidget(title)

        self.txt_nombre = QLineEdit()
        self.txt_nombre.setPlaceholderText("Nombre")
        layout.addWidget(self.txt_nombre)

        self.txt_apellido = QLineEdit()
        self.txt_apellido.setPlaceholderText("Apellido")
        layout.addWidget(self.txt_apellido)

        self.txt_rut = QLineEdit()
        self.txt_rut.setPlaceholderText("RUT (opcional)")
        layout.addWidget(self.txt_rut)

        self.txt_edad = QLineEdit()
        self.txt_edad.setPlaceholderText("Edad")
        layout.addWidget(self.txt_edad)

        self.txt_genero = QLineEdit()
        self.txt_genero.setPlaceholderText("Género (M/F/Otro)")
        layout.addWidget(self.txt_genero)

        btn_start = QPushButton("Comenzar Evaluación")
        btn_start.clicked.connect(self.start_evaluation)
        layout.addWidget(btn_start)

        self.setLayout(layout)

    def start_evaluation(self):
        db = SessionLocal()

        subject_id = DBManager.insert_subject(
            db,
            rut=self.txt_rut.text(),
            nombre=self.txt_nombre.text(),
            apellido=self.txt_apellido.text(),
            edad=int(self.txt_edad.text()),
            genero=self.txt_genero.text()
        )

        # crear evaluación
        evaluation_id = DBManager.insert_evaluation(db, subject_id)

        # abrir la ventana del test con subject_id y evaluation_id
        from ui.test_window import TestWindow
        self.test_window = TestWindow(subject_id, evaluation_id)
        self.test_window.show()
        self.close()
# Este módulo define un formulario para ingresar los datos del evaluado y comenzar una evaluación.