# ui/test_window.py
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QProgressBar
from PySide6.QtGui import QFont
from core.database import SessionLocal, DBManager
from core.loaders import load_items

class TestWindow(QWidget):
    def __init__(self, subject_id, evaluation_id):
        super().__init__()

        self.subject_id = subject_id
        self.evaluation_id = evaluation_id

        self.setWindowTitle("ECO – Test en Progreso")
        self.setMinimumSize(900, 600)

        self.items = load_items()
        self.index = 0

        self.db = SessionLocal()

        self.progress = QProgressBar()
        self.progress.setMaximum(len(self.items))
        self.progress.setValue(0)

        self.label = QLabel("")
        self.label.setFont(QFont("Segoe UI", 20))

        self.buttons = []
        btn_layout = QHBoxLayout()
        for i in range(1, 6):
            btn = QPushButton(str(i))
            btn.setFixedSize(70, 70)
            btn.setStyleSheet("font-size: 22px; border-radius: 8px;")
            btn.clicked.connect(lambda _, v=i: self.answer(v))
            self.buttons.append(btn)
            btn_layout.addWidget(btn)

        self.next_btn = QPushButton("Siguiente")
        self.next_btn.setFixedHeight(50)
        self.next_btn.clicked.connect(self.next_question)

        layout = QVBoxLayout()
        layout.addWidget(self.progress)
        layout.addWidget(self.label)
        layout.addLayout(btn_layout)
        layout.addWidget(self.next_btn)

        self.setLayout(layout)

        self.load_question()

    def load_question(self):
        item = self.items[self.index]
        self.label.setText(f"{item.numero}. {item.texto}")
        self.progress.setValue(self.index)

    def answer(self, value):
        item = self.items[self.index]

        # procesar reactivo negativo
        if item.es_negativo:
            processed = 6 - value
        else:
            processed = value

        # guardar en BD
        DBManager.insert_response(
            self.db,
            self.evaluation_id,
            item.id,
            value,
            processed
        )

    def next_question(self):
        if self.index + 1 >= len(self.items):
            self.finish_test()
        else:
            self.index += 1
            self.load_question()

    def finish_test(self):
        self.db.close()

        from ui.result_window import ResultWindow
        self.result_window = ResultWindow(self.subject_id, self.evaluation_id)
        self.result_window.show()
        self.close()
