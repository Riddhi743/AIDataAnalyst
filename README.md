# AI Data Analyst Agent

A multi-agent AI system that connects to a live sales database and uploaded business 
reports. Ask questions in plain language — the right specialist handles it automatically.

Built as a portfolio project demonstrating LangGraph orchestration, RAG, 
multi-agent routing, and production-grade agentic architecture.

---

## What it does

| Ask this | Goes to | Answers from |
|---|---|---|
| "Which category had the highest revenue?" | SQL agent | Live PostgreSQL sales table |
| "What does the report say about marketing?" | RAG agent | Uploaded PDF reports (ChromaDB) |
| "Predict next month's revenue" | ML agent | XGBoost trained on historical sales |
| "Show me the monthly revenue trend" | Viz agent | Plotly chart, type chosen automatically |

Past questions are remembered across a session — follow-up questions work naturally 
without repeating context.

---

## Architecture
User

└── Streamlit UI (port 8501)

└── FastAPI backend (port 8000)

└── LangGraph Supervisor Agent (Groq / llama-3.3-70b-versatile)

├── SQL Agent     → PostgreSQL

├── RAG Agent     → ChromaDB (vector store)

├── ML Agent      → XGBoost

├── Viz Agent     → Plotly

└── Memory        → PostgreSQL (history) + ChromaDB (semantic recall)
## Tech stack

- **LLM:** Groq API (`llama-3.3-70b-versatile`)
- **Agent framework:** LangGraph
- **Backend:** FastAPI + Uvicorn
- **Frontend:** Streamlit
- **SQL database:** PostgreSQL + SQLAlchemy
- **Vector store:** ChromaDB + sentence-transformers (`all-MiniLM-L6-v2`)
- **ML:** XGBoost + scikit-learn + pandas
- **Visualization:** Plotly

---
## Sample reports

Two sample reports are included in `data/uploads/` for demo purposes:
- `sample_report.pdf` — TechRetail Solutions FY 2024 annual report
- `sample_report2.pdf` — Q1 2026 retail performance summary

Upload either via the sidebar and ask questions about them to test the RAG agent.

## Run locally

**1. Clone and set up:**
```bash
git clone https://github.com/Riddhi743/ai-data-analyst.git
cd ai-data-analyst
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

**2. Create `.env`:**
GROQ_API_KEY=your_key_here

DATABASE_URL=postgresql://postgres:password@localhost:5432/analyst_db
**3. Start PostgreSQL and run:**
```bash
createdb analyst_db
uvicorn backend.main:app --reload   # terminal 1
streamlit run frontend/app.py       # terminal 2
```

---

## Run with Docker

```bash
# Add only GROQ_API_KEY to .env — Docker handles the rest
docker-compose up --build
```

Open `http://localhost:8501` — tables and synthetic data are created automatically on first start.

> Note: first build downloads the `all-MiniLM-L6-v2` embedding model (~80MB). 
> Subsequent starts are fast.

---

## Try these questions
Which product category had the highest revenue in November?

Show me the monthly revenue trend as a line chart

Predict next month's revenue

What percentage of total revenue came from Electronics? (pie chart)
Upload a PDF report in the sidebar, then:
What does the report say about customer retention?

Compare what the report says about Q4 with our actual sales data
---

## Project notes

The sales dataset is synthetic (12 months, ~700 transactions, 4 categories) 
with realistic seasonal patterns built in — a festive-season spike in Oct–Dec, 
a February dip, and weekend-driven purchasing for Furniture and Fitness Equipment.

The XGBoost forecast is trained on monthly aggregated data. With 12 months of 
history it produces a defensible trend-based prediction; it is not a production 
forecasting model.

Multi-document RAG is supported — upload multiple reports and ask cross-document 
questions. Each answer cites its source document.

---

## Author

Riddhi — [github.com/Riddhi743](https://github.com/Riddhi743)
