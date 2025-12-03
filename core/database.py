# core/database.py

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, scoped_session
import configparser
import os

# -----------------------------
# 1. Leer config desde config.ini
# -----------------------------
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "config.ini")

config = configparser.ConfigParser()
config.read(CONFIG_PATH, encoding="utf-8")

DB_USER = config["database"]["user"]
DB_PASS = config["database"]["password"]
DB_HOST = config["database"]["host"]
DB_PORT = config["database"]["port"]
DB_NAME = config["database"]["dbname"]

DATABASE_URL = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# -----------------------------
# 2. Crear engine y Session
# -----------------------------
engine = create_engine(
    DATABASE_URL,
    echo=False,             # pon True para ver SQLs por consola
    pool_size=10,
    max_overflow=20,
)

SessionLocal = scoped_session(
    sessionmaker(bind=engine, autoflush=False, autocommit=False)
)

Base = declarative_base()


# -----------------------------
# 3. Función para obtener sesión
# -----------------------------
def get_db():
    """Crea y entrega una sesión a la base de datos."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -----------------------------
# 4. Clase utilitaria DBManager
# -----------------------------
class DBManager:
    @staticmethod
    def get_item_by_numero(db, numero):
        from models.item import Item
        return db.query(Item).filter(Item.numero == numero).first()

    @staticmethod
    def get_all_items(db):
        from models.item import Item
        return db.query(Item).order_by(Item.numero).all()

    @staticmethod
    def insert_subject(db, rut, nombre, apellido, edad, genero):
        from models.subject import Subject
        subject = Subject(
            rut=rut, nombre=nombre, apellido=apellido,
            edad=edad, genero=genero,
        )
        db.add(subject)
        db.commit()
        db.refresh(subject)
        return subject.id

    @staticmethod
    def insert_evaluation(db, subject_id):
        from models.evaluation import Evaluation
        eval_obj = Evaluation(subject_id=subject_id)
        db.add(eval_obj)
        db.commit()
        db.refresh(eval_obj)
        return eval_obj.id

    @staticmethod
    def insert_response(db, evaluation_id, item_id, respuesta_raw, respuesta_proc):
        from models.response import Response
        resp = Response(
            evaluation_id=evaluation_id,
            item_id=item_id,
            respuesta=respuesta_raw,
            respuesta_proc=respuesta_proc,
        )
        db.add(resp)
        db.commit()
        db.refresh(resp)
        return resp.id
