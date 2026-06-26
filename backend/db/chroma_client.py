import chromadb
from chromadb.utils import embedding_functions

# Persistent client — embeddings survive restarts
client = chromadb.PersistentClient(path="./chroma_storage")

# Free, local embedding model — no API calls needed
embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

def get_collection(name: str = "documents"):
    return client.get_or_create_collection(
        name=name,
        embedding_function=embed_fn
    )

def list_ingested_documents() -> dict:
    collection = get_collection()
    all_data = collection.get()
    sources = {}
    for meta in all_data["metadatas"]:
        source = meta.get("source", "unknown")
        sources[source] = sources.get(source, 0) + 1
    return sources