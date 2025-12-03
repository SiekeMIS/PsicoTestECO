from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship
from core.database import Base

class Metacompetencia(Base):
    __tablename__ = "metacompetencias"

    id = Column(Integer, primary_key=True)
    nombre = Column(String(150), nullable=False)
    descripcion = Column(Text)

    competencias = relationship("Competencia", back_populates="metacompetencia")
    niveles = relationship("NivelMetacompetencia", back_populates="metacompetencia")