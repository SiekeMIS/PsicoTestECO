from sqlalchemy import Column, Integer, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from core.database import Base

class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(Integer, unique=True, nullable=False)
    texto = Column(Text, nullable=False)
    es_negativo = Column(Boolean, default=False)

    competencia_id = Column(Integer, ForeignKey("competencias.id"), nullable=False)
    competencia = relationship("Competencia", back_populates="items")
    respuestas = relationship("Response", back_populates="item")