from app.core.database import engine, Base
from sqlalchemy import text
from app.models.document import DocumentChunk

def init_db():
    print("Creating tables...")
    # Enable pgvector extension
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    print("Tables created.")

if __name__ == "__main__":
    init_db()
