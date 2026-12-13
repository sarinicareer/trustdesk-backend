
from pathlib import Path
import re

from app.database.session import SessionLocal
from app.features.knowledge.schemas import (
    KnowledgeDocumentInput,
    KnowledgeIngestRequest,
)
from app.features.knowledge.service import ingest_documents


# Project root: Trust-Desk/
PROJECT_ROOT = Path(__file__).resolve().parents[2]

KNOWLEDGE_DIR = PROJECT_ROOT / "data" / "knowledge_base"


def extract_metadata(content: str, file_path: Path):
    title_match = re.search(
        r"^#\s+(.+)$", content, re.MULTILINE
    )

    doc_id_match = re.search(
        r"^Doc ID:\s*(.+)$", content, re.MULTILINE
    )

    audience_match = re.search(
        r"^Audience:\s*(.+)$", content, re.MULTILINE
    )

    if not title_match:
        raise ValueError(f"Missing title in {file_path.name}")

    if not doc_id_match:
        raise ValueError(f"Missing Doc ID in {file_path.name}")

    if not audience_match:
        raise ValueError(f"Missing Audience in {file_path.name}")

    return {
        "title": title_match.group(1).strip(),
        "doc_id": doc_id_match.group(1).strip(),
        "audience": audience_match.group(1).strip(),
    }


def load_markdown_documents():
    if not KNOWLEDGE_DIR.exists():
        raise FileNotFoundError(
            f"Knowledge base directory not found: {KNOWLEDGE_DIR}"
        )

    markdown_files = sorted(KNOWLEDGE_DIR.glob("*.md"))

    if not markdown_files:
        print("No Markdown files found.")
        return []

    print(f"Found {len(markdown_files)} Markdown files.")

    documents = []

    for file_path in markdown_files:
        print(f"\nReading: {file_path.name}")

        content = file_path.read_text(encoding="utf-8")

        metadata = extract_metadata(content, file_path)

        source_path = file_path.relative_to(
            PROJECT_ROOT
        ).as_posix()

        document = KnowledgeDocumentInput(
            doc_id=metadata["doc_id"],
            title=metadata["title"],
            content=content,
            source_path=source_path,
            audience=metadata["audience"],
        )

        documents.append(document)

        print(f"Document ID: {metadata['doc_id']}")
        print(f"Title: {metadata['title']}")

    return documents


def main():
    print("Starting knowledge base ingestion...\n")

    documents = load_markdown_documents()

    if not documents:
        return

    request = KnowledgeIngestRequest(
        documents=documents
    )

    db = SessionLocal()

    try:
        response = ingest_documents(db, request)

        print("\nKnowledge base ingestion completed!")
        print(f"Documents ingested: {response.ingested}")

        for doc_id in response.document_ids:
            print(f"  - {doc_id}")

    except Exception as exc:
        print(f"\nKnowledge base ingestion failed: {exc}")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
