from core.database import SessionLocal, DBManager

def load_items():
    db = SessionLocal()
    items = DBManager.get_all_items(db)
    db.close()
    return items
