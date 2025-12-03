from sqlalchemy import Column, Integer, String, TIMESTAMP
from core.database import Base

class Subject(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True)
    rut = Column(String(30))
    nombre = Column(String(120), nullable=False)
    apellido = Column(String(120))
    edad = Column(Integer)
    genero = Column(String(20))
    fecha_registro = Column(TIMESTAMP)
    fecha_nacimiento = Column(TIMESTAMP)