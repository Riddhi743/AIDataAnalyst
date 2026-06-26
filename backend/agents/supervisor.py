import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

ROUTES = ["sql", "rag", "ml", "viz"]

ROUTING_PROMPT = """You are a routing supervisor for a data analyst AI system.
Based on the user's question, decide which specialist agent should handle it.

Agents:
- sql: questions about the LIVE sales database (table: sales, contains transactional records from Jan-Mar 2024 ONLY — categories, products, revenue totals, quantities, rankings, comparisons)
- rag: questions about uploaded documents, PDF reports, or written summaries — including ANY question mentioning a specific quarter, fiscal year, or "report" that isn't clearly about the live 2024 sales table
- ml: predictions, forecasts, "next month", trends, anomaly detection
- viz: requests for charts, graphs, plots, visualizations

Important: the sales database only contains 2024 data. Any question referencing a year other than 2024, or referencing a "report," "document," "summary," or a specific quarter like Q1/Q2/Q3/Q4, should route to rag — it is asking about uploaded report content, not the live database.

Respond with ONLY one word: sql, rag, ml, or viz. No explanation.

Examples:
Question: "Which category has the highest revenue?"
Answer: sql

Question: "What does the Q1 report say about customer satisfaction?"
Answer: rag

Question: "What was the total revenue in Q1 2026?"
Answer: rag

Question: "What was the revenue last month?"
Answer: sql

Question: "Predict next month's revenue"
Answer: ml

Question: "Show me a bar chart of sales by category"
Answer: viz

Question: "{question}"
Answer:"""

def route_question(question: str) -> str:
    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=10,
        temperature=0,
        messages=[{"role": "user", "content": ROUTING_PROMPT.format(question=question)}]
    )
    route = response.choices[0].message.content.strip().lower()
    return route if route in ROUTES else "sql"  # safe fallback

if __name__ == "__main__":
    print(route_question("Predict next month's revenue"))
    print(route_question("Show me a chart of revenue by category"))
    print(route_question("What was the Q1 revenue growth?"))