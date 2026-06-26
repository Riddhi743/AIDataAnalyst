from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from backend.db.postgres import run_query
from backend.agents.rag_agent import answer_with_rag
from backend.agents.pdf_processor import ingest_pdf
from backend.graph.sql_graph import graph as sql_graph
from backend.graph.main_graph import graph as main_graph
import uuid
from backend.db.memory_store import save_conversation, save_memory_embedding, retrieve_similar_memories, get_recent_conversations
from backend.db.chroma_client import list_ingested_documents
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    from backend.db.postgres import setup_sample_data
    from backend.db.generate_synthetic_data import seed_synthetic_sales
    setup_sample_data()
    seed_synthetic_sales()
    yield

app = FastAPI(title="AI Data Analyst", lifespan=lifespan)

class QueryRequest(BaseModel):
    sql: str

@app.get("/health")
def health():
    return {"status": "running"}

@app.post("/query")
def query_db(req: QueryRequest):
    try:
        df = run_query(req.sql)
        return {"data": df.to_dict(orient="records"), "rows": len(df)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
class RAGRequest(BaseModel):
    query: str

@app.post("/rag-query")
def rag_query(req: RAGRequest):
    try:
        result = answer_with_rag(req.query)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/ingest-pdf")
def ingest(filepath: str, doc_name: str):
    try:
        chunks = ingest_pdf(filepath, doc_name)
        return {"status": "ingested", "chunks": chunks}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/documents")
def documents():
    return {"documents": list_ingested_documents()}

class NLQueryRequest(BaseModel):
    question: str

@app.post("/sql-agent")
def sql_agent_endpoint(req: NLQueryRequest):
    try:
        result = sql_graph.invoke({"question": req.question})
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e)) 

class AgentRequest(BaseModel):
    question: str
    session_id: str | None = None

@app.post("/agent")
def agent_endpoint(req: AgentRequest):
    session_id = req.session_id or str(uuid.uuid4())
    try:
        # Long-term semantic recall: check for similar past questions first
        similar_memories = retrieve_similar_memories(req.question)

        # Short-term: thread-based state via MemorySaver
        config = {"configurable": {"thread_id": session_id}}
        result = main_graph.invoke({"question": req.question}, config=config)

        # Build a loggable summary depending on which agent answered
        response_summary = result.get("answer") or str(result.get("result")) or "chart generated"

        # Long-term: persist to PostgreSQL + ChromaDB
        save_conversation(session_id, req.question, result.get("route", "unknown"), response_summary)
        save_memory_embedding(session_id, req.question, response_summary)

        result["session_id"] = session_id
        result["similar_past_questions"] = similar_memories
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/memory/{session_id}")
def memory_history(session_id: str, limit: int = 5):
    return {"session_id": session_id, "history": get_recent_conversations(session_id, limit)}