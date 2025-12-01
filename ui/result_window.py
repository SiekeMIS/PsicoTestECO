# ui/result_window.py
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QPushButton
from PySide6.QtGui import QFont

class ResultWindow(QWidget):
    def __init__(self, resultados):
        super().__init__()

        self.setWindowTitle("Resultados Test ECO")
        self.setMinimumSize(900, 600)

        layout = QVBoxLayout()

        title = QLabel("Resultados del Test")
        title.setFont(QFont("Segoe UI", 24))

        layout.addWidget(title)

        # TODO: agregar gráfico
        btn_pdf = QPushButton("Exportar PDF")
        btn_pdf.setFixedHeight(40)

        layout.addWidget(btn_pdf)
        self.setLayout(layout)
