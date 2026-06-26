import json
import os
import pandas as pd
import plotly.express as px
from groq import Groq
from dotenv import load_dotenv
from backend.db.postgres import run_query

load_dotenv()
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

CHART_SELECTION_PROMPT = """You are a data visualization expert. Based on the user's question, decide the best chart configuration.

Available data: a "sales" table with columns: product, category, revenue, quantity, sale_date (2024 dates)

Decide:
- chart_type: one of "bar", "line", "pie"
  - "bar": comparing totals across categories/products (e.g. "compare", "by category", "which product")
  - "line": showing a trend over time (e.g. "trend", "over time", "monthly", "by month")
  - "pie": showing proportion or share of a whole (e.g. "share", "percentage", "proportion", "breakdown")
- group_by: one of "category", "product", "month"
- metric: one of "revenue", "quantity"

Respond with ONLY a JSON object, no explanation, no markdown fences.
Example: {{"chart_type": "bar", "group_by": "category", "metric": "revenue"}}

Question: "{question}"
JSON:"""

VALID_CHART_TYPES = {"bar", "line", "pie"}
VALID_GROUP_BY = {"category", "product", "month"}
VALID_METRICS = {"revenue", "quantity"}

def get_chart_spec(question: str) -> dict:
    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=100,
        temperature=0,
        messages=[{"role": "user", "content": CHART_SELECTION_PROMPT.format(question=question)}]
    )
    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()

    try:
        spec = json.loads(raw)
    except json.JSONDecodeError:
        spec = {}

    # Validate against the whitelist — never trust LLM output directly
    if spec.get("chart_type") not in VALID_CHART_TYPES:
        spec["chart_type"] = "bar"
    if spec.get("group_by") not in VALID_GROUP_BY:
        spec["group_by"] = "category"
    if spec.get("metric") not in VALID_METRICS:
        spec["metric"] = "revenue"

    return spec

def build_chart(spec: dict) -> dict:
    chart_type, group_by, metric = spec["chart_type"], spec["group_by"], spec["metric"]

    if group_by == "month":
        df = run_query(f"SELECT sale_date, {metric} FROM sales")
        df["sale_date"] = pd.to_datetime(df["sale_date"])
        df["month"] = df["sale_date"].dt.to_period("M").astype(str)
        grouped = df.groupby("month")[metric].sum().reset_index()
        x_col = "month"
    else:
        grouped = run_query(f"SELECT {group_by}, SUM({metric}) as {metric} FROM sales GROUP BY {group_by}")
        x_col = group_by

    title = f"{metric.capitalize()} by {group_by.capitalize()}"

    if chart_type == "line":
        fig = px.line(grouped, x=x_col, y=metric, markers=True, title=title)
    elif chart_type == "pie":
        fig = px.pie(grouped, names=x_col, values=metric, title=title)
    else:
        fig = px.bar(grouped, x=x_col, y=metric, title=title)

    return json.loads(fig.to_json())

def run_viz_agent(question: str) -> dict:
    spec = get_chart_spec(question)
    chart = build_chart(spec)
    return {"question": question, "chart": chart, "spec": spec}

if __name__ == "__main__":
    for q in [
        "Show me a chart of revenue by category",
        "What's the monthly revenue trend?",
        "Show me the percentage share of revenue by category",
        "Compare quantity sold by product"
    ]:
        result = run_viz_agent(q)
        print(f"\nQ: {q}\nSpec: {result['spec']}")