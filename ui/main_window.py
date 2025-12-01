# ui/main_window.py
from PySide6.QtWidgets import QMainWindow, QWidget, QPushButton, QVBoxLayout, QLabel
from PySide6.QtGui import QIcon, QFont

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("ECO – Evaluación de Competencias")
        self.setMinimumSize(900, 600)

        layout = QVBoxLayout()
        layout.setContentsMargins(80, 80, 80, 80)
        layout.setSpacing(40)

        title = QLabel("Test ECO")
        title.setFont(QFont("Segoe UI", 32))
        title.setStyleSheet("color: #2b2b2b;")

        btn_start = QPushButton("Nueva Evaluación")
        btn_start.setFixedHeight(60)
        btn_start.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                border-radius: 10px;
                color: white;
                font-size: 20px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)

        btn_history = QPushButton("Ver Evaluaciones Anteriores")
        btn_history.setFixedHeight(60)
        btn_history.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                border-radius: 10px;
                color: white;
                font-size: 20px;
            }
            QPushButton:hover {
                background-color: #0b7dda;
            }
        """)

        layout.addWidget(title)
        layout.addWidget(btn_start)
        layout.addWidget(btn_history)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # señales
        btn_start.clicked.connect(self.open_test)

    # para conectar con otra ventana
    def open_test(self):
        from ui.test_window import TestWindow
        self.test_window = TestWindow()
        self.test_window.show()
        self.close()
