
from sqlalchemy import select

from app.database.session import SessionLocal
from app.features.knowledge.model import KnowledgeChunk
from app.features.knowledge.embedding import (
    generate_document_embedding,
)


BATCH_SIZE = 10


def reembed_knowledge():
    db = SessionLocal()

    try:
        total = db.query(KnowledgeChunk).count()

        print(f"Found {total} knowledge chunks.")
        print("Starting Voyage AI re-embedding...\n")

        updated = 0

        for offset in range(0, total, BATCH_SIZE):

            chunks = db.execute(
                select(KnowledgeChunk)
                .order_by(KnowledgeChunk.chunk_id)
                .offset(offset)
                .limit(BATCH_SIZE)
            ).scalars().all()

            for chunk in chunks:
                embedding = generate_document_embedding(
                    chunk.content
                )

                if len(embedding) != 512:
                    raise ValueError(
                        f"Invalid embedding dimensions for "
                        f"chunk {chunk.chunk_id}: {len(embedding)}"
                    )

                chunk.embedding = embedding
                updated += 1

                print(
                    f"Updated chunk {chunk.chunk_id} "
                    f"({updated}/{total})"
                )

            # Save each batch
            db.commit()

        print("\nRe-embedding completed successfully!")
        print(f"Total chunks updated: {updated}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    reembed_knowledge()
