from sqlalchemy import Column, Integer, ForeignKey, TIMESTAMP
from core.database import Base

class Response(Base):
    __tablename__ = "responses"

    id = Column(Integer, primary_key=True)
    evaluation_id = Column(Integer, ForeignKey("evaluations.id"), nullable=False)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)

    respuesta = Column(Integer)      # valor 1–5
    respuesta_proc = Column(Integer) # invertida si corresponde
    fecha = Column(TIMESTAMP)
    tiempo = Column(Integer)        # en segundos