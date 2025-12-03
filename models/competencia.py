from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from core.database import Base

class Competencia(Base):
    __tablename__ = "competencias"

    id = Column(Integer, primary_key=True)
    nombre = Column(String(150), nullable=False)
    descripcion = Column(Text)

    metacompetencia_id = Column(Integer, ForeignKey("metacompetencias.id"), nullable=False)
    items = relationship("Item", back_populates="competencia")
    metacompetencia = relationship("Metacompetencia", back_populates="competencias")
    resultados_aprendizaje = relationship("ResultadoAprendizaje", back_populates="competencia")