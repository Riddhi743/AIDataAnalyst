import uuid
import hashlib
from pypdf import PdfReader
from backend.db.chroma_client import get_collection

def get_text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def extract_text_from_pdf(filepath: str) -> str:
    reader = PdfReader(filepath)
    return "\n".join(page.extract_text() or "" for page in reader.pages)

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """Simple sliding-window chunking by word count."""
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks

def ingest_pdf(filepath: str, doc_name: str, force: bool = False) -> int:
    collection = get_collection()
    text = extract_text_from_pdf(filepath)
    content_hash = get_text_hash(text)

    existing_by_hash = collection.get(where={"content_hash": content_hash})
    if existing_by_hash["ids"] and not force:
        existing_source = existing_by_hash["metadatas"][0]["source"]
        print(f"This exact content was already ingested as '{existing_source}'. Skipping (pass force=True to ingest anyway).")
        return len(existing_by_hash["ids"])

    existing_by_name = collection.get(where={"source": doc_name})
    if existing_by_name["ids"]:
        if force:
            collection.delete(ids=existing_by_name["ids"])
        else:
            print(f"'{doc_name}' already has {len(existing_by_name['ids'])} chunks. Skipping (pass force=True to re-ingest).")
            return len(existing_by_name["ids"])

    chunks = chunk_text(text)
    ids = [f"{doc_name}_{i}_{uuid.uuid4().hex[:8]}" for i in range(len(chunks))]
    metadatas = [{"source": doc_name, "chunk_index": i, "content_hash": content_hash} for i in range(len(chunks))]
    collection.add(documents=chunks, ids=ids, metadatas=metadatas)

    print(f"Ingested {len(chunks)} chunks from {doc_name}")
    return len(chunks)

if __name__ == "__main__":
    ingest_pdf("data/uploads/sample_report.pdf", "sample_report")