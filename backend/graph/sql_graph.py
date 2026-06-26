from typing import TypedDict, Optional
from langgraph.graph import StateGraph, START, END
from backend.agents.sql_agent import run_sql_agent

# State is the shared object that flows through every node in the graph
class AgentState(TypedDict):
    question: str
    sql_query: Optional[str]
    result: Optional[list]
    error: Optional[str]

def sql_node(state: AgentState) -> AgentState:
    """A LangGraph node is just a function: takes state, returns updated state."""
    outcome = run_sql_agent(state["question"])
    return {
        "question": state["question"],
        "sql_query": outcome["sql"],
        "result": outcome["result"],
        "error": outcome["error"]
    }

# Build the graph
builder = StateGraph(AgentState)
builder.add_node("sql_agent", sql_node)
builder.add_edge(START, "sql_agent")
builder.add_edge("sql_agent", END)

graph = builder.compile()

if __name__ == "__main__":
    result = graph.invoke({"question": "What is the total revenue from Electronics?"})
    print(result)