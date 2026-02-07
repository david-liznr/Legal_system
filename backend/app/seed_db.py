from app.core.database import SessionLocal, engine, Base
from app.models.document import DocumentChunk
from sentence_transformers import SentenceTransformer
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def seed_db():
    session = SessionLocal()
    
    # Check if data already exists
    if session.query(DocumentChunk).count() > 0:
        logger.info("Database already contains data. Skipping seed.")
        return

    logger.info("Loading embedding model...")
    model = SentenceTransformer("sentence-transformers/all-mpnet-base-v2")

    # Sample data related to Section 420 IPC and Bail
    docs = [
        {
            "text": "Section 420 of the Indian Penal Code (IPC) deals with Cheating and dishonestly inducing delivery of property. Whoever cheats and thereby dishonestly induces the person deceived to deliver any property to any person, or to make, alter or destroy the whole or any part of a valuable security, or anything which is signed or sealed, and which is capable of being converted into a valuable security, shall be punished with imprisonment of either description for a term which may extend to seven years, and shall also be liable to fine.",
            "metadata_": {"citation": "Section 420 IPC", "source": "Indian Penal Code", "type": "Statute"},
            "case_type": "Criminal",
            "court": "Any"
        },
        {
            "text": "Grant of Bail in cases of 420 IPC: The offense under Section 420 is non-bailable and cognizable. However, bail can be granted by the High Court or Court of Session under Section 439 of CrPC. The court considers factors such as the nature of accusation, severity of punishment, apprehension of tampering with evidence, and flight risk.",
            "metadata_": {"citation": "Legal Principle", "source": "CrPC Commentary", "type": "Commentary"},
            "case_type": "Criminal",
            "court": "Delhi High Court"
        },
        {
            "text": "Anticipatory Bail: Under Section 438 of the Code of Criminal Procedure, any person who has reason to believe that he may be arrested on accusation of having committed a non-bailable offence, may apply to the High Court or the Court of Session for a direction under this section that in the event of such arrest he shall be released on bail.",
            "metadata_": {"citation": "Section 438 CrPC", "source": "CrPC", "type": "Statute"},
            "case_type": "Criminal",
            "court": "Any"
        }
    ]

    logger.info("Generating embeddings and inserting entries...")
    for doc in docs:
        embedding = model.encode(doc["text"]).tolist()
        db_obj = DocumentChunk(
            text=doc["text"],
            embedding=embedding,
            metadata_=doc["metadata_"],
            case_type=doc["case_type"],
            court=doc["court"]
        )
        session.add(db_obj)
    
    session.commit()
    logger.info(f"Successfully added {len(docs)} documents.")
    session.close()

if __name__ == "__main__":
    seed_db()
