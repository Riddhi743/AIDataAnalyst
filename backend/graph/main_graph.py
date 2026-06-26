from typing import TypedDict, Optional, Any
from langgraph.graph import StateGraph, START, END
from backend.agents.supervisor import route_question
from backend.agents.sql_agent import run_sql_agent
from backend.agents.rag_agent import answer_with_rag
from backend.agents.ml_agent import run_ml_agent
from backend.agents.viz_agent import run_viz_agent
from langgraph.checkpoint.memory import MemorySaver

class AgentState(TypedDict):
    question: str
    route: Optional[str]
    sql_query: Optional[str]
    result: Optional[Any]
    answer: Optional[str]
    chart: Optional[dict]
    error: Optional[str]

def supervisor_node(state: AgentState) -> AgentState:
    route = route_question(state["question"])
    return {
        "question": state["question"],
        "route": route,
        "sql_query": None,
        "result": None,
        "answer": None,
        "chart": None,
        "error": None
    }

def sql_node(state: AgentState) -> AgentState:
    outcome = run_sql_agent(state["question"])
    return {**state, "sql_query": outcome["sql"], "result": outcome["result"], "error": outcome["error"]}

def rag_node(state: AgentState) -> AgentState:
    outcome = answer_with_rag(state["question"])
    return {**state, "answer": outcome["answer"], "result": outcome["sources"]}

def ml_node(state: AgentState) -> AgentState:
    outcome = run_ml_agent(state["question"])
    return {**state, "result": outcome["result"]}

def viz_node(state: AgentState) -> AgentState:
    outcome = run_viz_agent(state["question"])
    return {**state, "chart": outcome["chart"]}

def route_decision(state: AgentState) -> str:
    return state["route"]

builder = StateGraph(AgentState)
builder.add_node("supervisor", supervisor_node)
builder.add_node("sql_agent", sql_node)
builder.add_node("rag_agent", rag_node)
builder.add_node("ml_agent", ml_node)
builder.add_node("viz_agent", viz_node)

builder.add_edge(START, "supervisor")
builder.add_conditional_edges(
    "supervisor",
    route_decision,
    {"sql": "sql_agent", "rag": "rag_agent", "ml": "ml_agent", "viz": "viz_agent"}
)
builder.add_edge("sql_agent", END)
builder.add_edge("rag_agent", END)
builder.add_edge("ml_agent", END)
builder.add_edge("viz_agent", END)

# Compile once, checkpointer attached from the start
checkpointer = MemorySaver()
graph = builder.compile(checkpointer=checkpointer)

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "smoke-test"}}
    questions = [
        "Which category has the highest revenue?",
        "What was the Q1 2026 total revenue per the report?",
        "Predict next month's revenue",
        "Show me a chart of revenue by category"
    ]
    for q in questions:
        result = graph.invoke({"question": q}, config=config)
        print(f"\nQ: {q}\nRoute: {result['route']}")