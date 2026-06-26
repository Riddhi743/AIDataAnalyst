import os
from groq import Groq
from backend.db.postgres import run_query
from dotenv import load_dotenv

load_dotenv()
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Giving the LLM the schema keeps it from hallucinating column names
SCHEMA_CONTEXT = """
Table: sales
Columns:
  id (SERIAL, primary key)
  product (VARCHAR)
  category (VARCHAR)
  revenue (FLOAT)
  quantity (INT)
  sale_date (DATE)
"""

def nl_to_sql(question: str) -> str:
    prompt = f"""You are a SQL expert. Convert the question into a PostgreSQL query.

Schema:
{SCHEMA_CONTEXT}

Rules:
- Return ONLY the SQL query, no explanation, no markdown fences
- Use only the table/columns shown above
- Always use SELECT (never INSERT/UPDATE/DELETE)
- For text comparisons (category, product), use ILIKE instead of = for case-insensitive matching

Question: {question}

SQL:"""

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=200,
        temperature=0,
        messages=[{"role": "user", "content": prompt}]
    )

    sql = response.choices[0].message.content.strip()
    # Strip markdown fences if the model adds them anyway
    sql = sql.replace("```sql", "").replace("```", "").strip()
    return sql

def run_sql_agent(question: str) -> dict:
    sql = nl_to_sql(question)

    # Basic safety check before execution
    if not sql.upper().startswith("SELECT"):
        return {"question": question, "sql": sql, "error": "Only SELECT queries are allowed", "result": None}

    try:
        df = run_query(sql)
        return {
            "question": question,
            "sql": sql,
            "result": df.to_dict(orient="records"),
            "error": None
        }
    except Exception as e:
        return {"question": question, "sql": sql, "error": str(e), "result": None}

if __name__ == "__main__":
    result = run_sql_agent("Which category has the highest total revenue?")
    print("SQL:", result["sql"])
    print("Result:", result["result"])