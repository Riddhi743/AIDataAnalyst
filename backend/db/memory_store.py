import uuid
from datetime import datetime
from sqlalchemy import text
from backend.db.postgres import engine
from backend.db.chroma_client import get_collection

def save_conversation(session_id: str, user_query: str, agent_used: str, response: str):
    with engine.connect() as conn:
        conn.execute(text("""
            INSERT INTO conversations (session_id, user_query, agent_used, response)
            VALUES (:session_id, :user_query, :agent_used, :response)
        """), {
            "session_id": session_id,
            "user_query": user_query,
            "agent_used": agent_used,
            "response": response
        })
        conn.commit()

def get_recent_conversations(session_id: str, limit: int = 5) -> list[dict]:
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT user_query, agent_used, response, created_at
            FROM conversations
            WHERE session_id = :session_id
            ORDER BY created_at DESC
            LIMIT :limit
        """), {"session_id": session_id, "limit": limit})
        return [dict(row._mapping) for row in result]

def save_memory_embedding(session_id: str, question: str, answer: str):
    collection = get_collection("memory")
    memory_id = f"mem_{uuid.uuid4().hex[:12]}"
    collection.add(
        documents=[question],
        ids=[memory_id],
        metadatas=[{
            "session_id": session_id,
            "answer": str(answer)[:500],
            "timestamp": datetime.utcnow().isoformat()
        }]
    )

def retrieve_similar_memories(question: str, n_results: int = 3) -> list[dict]:
    collection = get_collection("memory")
    count = collection.count()
    if count == 0:
        return []
    results = collection.query(query_texts=[question], n_results=min(n_results, count))
    memories = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        memories.append({
            "past_question": doc,
            "past_answer": meta.get("answer"),
            "timestamp": meta.get("timestamp")
        })
    return memories