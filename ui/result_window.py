from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem
from PySide6.QtGui import QFont
from core.database import SessionLocal
from sqlalchemy import text

class ResultWindow(QWidget):
    def __init__(self, subject_id, evaluation_id):
        super().__init__()

        self.subject_id = subject_id
        self.evaluation_id = evaluation_id

        self.setWindowTitle("Resultados del Test ECO")
        self.setMinimumSize(1000, 650)

        layout = QVBoxLayout()
        layout.setSpacing(20)

        title = QLabel("Resultados del Test ECO")
        title.setFont(QFont("Segoe UI", 24))
        layout.addWidget(title)

        # datos del evaluado
        subject_info = self.get_subject_info()
        lbl_info = QLabel(f"Evaluado: {subject_info['nombre']} {subject_info['apellido']}     RUT: {subject_info['rut']}     Edad: {subject_info['edad']}")
        lbl_info.setFont(QFont("Segoe UI", 14))
        layout.addWidget(lbl_info)

        # tabla de puntajes de competencia
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Competencia", "Puntaje PD", "Metacompetencia"])
        layout.addWidget(self.table)

        # cargar puntajes en tabla
        self.load_scores()

        # botón PDF
        btn_pdf = QPushButton("Generar Informe PDF")
        btn_pdf.setFixedHeight(50)
        # todavía no implementamos PDF, dejaremos un print
        btn_pdf.clicked.connect(lambda: print("PDF aún no implementado"))
        layout.addWidget(btn_pdf)

        self.setLayout(layout)


    # --------------------------------------------------------------
    # Obtener info del evaluado
    # --------------------------------------------------------------
    def get_subject_info(self):
        db = SessionLocal()
        query = text("""
            SELECT nombre, apellido, rut, edad
            FROM subjects
            WHERE id = :id
        """)
        result = db.execute(query, {"id": self.subject_id}).fetchone()
        db.close()

        return {
            "nombre": result[0],
            "apellido": result[1],
            "rut": result[2],
            "edad": result[3]
        }


    # --------------------------------------------------------------
    # Cargar puntajes
    # --------------------------------------------------------------
    def load_scores(self):
        db = SessionLocal()

        query = text("""
            SELECT c.nombre AS competencia,
                   SUM(r.respuesta_proc) AS puntaje,
                   m.nombre AS metacompetencia
            FROM responses r
            JOIN items i ON r.item_id = i.id
            JOIN competencias c ON i.competencia_id = c.id
            JOIN metacompetencias m ON c.metacompetencia_id = m.id
            WHERE r.evaluation_id = :ev
            GROUP BY c.id, c.nombre, m.nombre
            ORDER BY c.id;
        """)

        results = db.execute(query, {"ev": self.evaluation_id}).fetchall()
        db.close()

        self.table.setRowCount(len(results))

        for row_index, row in enumerate(results):
            competencia, puntaje, meta = row

            self.table.setItem(row_index, 0, QTableWidgetItem(competencia))
            self.table.setItem(row_index, 1, QTableWidgetItem(str(puntaje)))
            self.table.setItem(row_index, 2, QTableWidgetItem(meta))
            