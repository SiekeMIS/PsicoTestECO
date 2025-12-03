from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, TIMESTAMP
from core.database import Base

class Evaluation(Base):
    __tablename__ = "evaluations"

    id = Column(Integer, primary_key=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)

    fecha = Column(TIMESTAMP)
    tipo_test = Column(String(50), default="ECO")

    indice_inconsistencia = Column(Integer)
    indice_impresion = Column(Integer)
    indice_involucramiento = Column(Integer)
    valido = Column(Boolean, default=True)

    puntaje_global = Column(Integer)
    percentil_global = Column(Integer)
    interpretacion_global = Column(String)
    categoria_global = Column(String)