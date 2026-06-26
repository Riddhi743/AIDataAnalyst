import os
from groq import Groq
from backend.db.chroma_client import get_collection
from dotenv import load_dotenv

load_dotenv()
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def retrieve_context(query: str, n_results: int = 3) -> list[dict]:
    collection = get_collection()
    results = collection.query(query_texts=[query], n_results=n_results)
    if not results["documents"][0]:
        return []

    chunks = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        chunks.append({"text": doc, "source": meta.get("source", "unknown")})
    return chunks

def answer_with_rag(query: str) -> dict:
    chunks = retrieve_context(query)

    if not chunks:
        return {"answer": "No relevant documents found.", "sources": []}

    context = "\n\n---\n\n".join(f"[Source: {c['source']}]\n{c['text']}" for c in chunks)
    prompt = f"""Answer the question using ONLY the context below. Each excerpt is labeled
with its source document. If multiple sources are relevant, synthesize across them and
mention which source(s) you used. If the answer isn't in the context, say so clearly.

Context:
{context}

Question: {query}"""

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}]
    )

    return {
        "answer": response.choices[0].message.content,
        "sources": chunks
    }


if __name__ == "__main__":
    result = answer_with_rag("What was the revenue growth in Q3?")
    print(result["answer"])