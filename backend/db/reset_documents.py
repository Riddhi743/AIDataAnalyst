from backend.db.chroma_client import client

def reset_documents_collection():
    try:
        client.delete_collection("documents")
        print("Cleared old 'documents' collection.")
    except Exception as e:
        print(f"Nothing to clear (or error): {e}")

if __name__ == "__main__":
    reset_documents_collection()