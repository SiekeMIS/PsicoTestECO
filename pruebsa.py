from core.database import SessionLocal, engine
from sqlalchemy import text

session = SessionLocal()

try:
    result = session.execute(text("SELECT tablename FROM pg_tables WHERE schemaname='public';"))
    print("Tablas en la base de datos:")
    for row in result:
        print(row[0])
finally:
    session.close()
# Este script conecta a la base de datos y lista todas las tablas en el esquema público.