import streamlit as st
import requests
import json
import plotly.graph_objects as go
import uuid
import os

st.set_page_config(page_title="TechRetail Data Analyst", layout="wide", page_icon="◆")

API_URL = os.environ.get("API_URL", "http://localhost:8000")

ROUTE_LABELS = {"sql": "Live data", "rag": "From report", "ml": "Forecast", "viz": "Chart"}
ROUTE_CLASS = {"sql": "route-sql", "rag": "route-rag", "ml": "route-ml", "viz": "route-viz"}

def route_badge(route: str) -> str:
    label = ROUTE_LABELS.get(route, route)
    cls = ROUTE_CLASS.get(route, "route-sql")
    return f'<span class="route-badge {cls}">{label}</span>'

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap');

.stApp {
    background-color: #11151C;
    color: #EDEAE3;
    font-family: 'IBM Plex Sans', sans-serif;
}
[data-testid="stSidebar"] {
    background-color: #161B24;
    border-right: 1px solid #262C38;
}
[data-testid="stSidebar"] * { color: #EDEAE3; }
h1, h2, h3 { font-family: 'IBM Plex Mono', monospace !important; letter-spacing: -0.01em; }
.stChatMessage {
    background-color: #1A2029;
    border-radius: 10px;
    border: 1px solid #262C38;
}
.stButton button {
    background-color: #1A2029;
    color: #EDEAE3;
    border: 1px solid #2E3645;
    border-radius: 6px;
}
.stButton button:hover { border-color: #D98B3D; color: #D98B3D; }

.route-badge {
    display: inline-block;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 3px 10px;
    border-radius: 4px;
    margin-bottom: 10px;
}
.route-sql { background-color: rgba(217, 139, 61, 0.15); color: #D98B3D; border: 1px solid rgba(217, 139, 61, 0.35); }
.route-rag { background-color: rgba(111, 162, 135, 0.15); color: #6FA287; border: 1px solid rgba(111, 162, 135, 0.35); }
.route-ml  { background-color: rgba(91, 133, 170, 0.15); color: #5B85AA; border: 1px solid rgba(91, 133, 170, 0.35); }
.route-viz { background-color: rgba(193, 124, 116, 0.15); color: #C17C74; border: 1px solid rgba(193, 124, 116, 0.35); }
</style>
""", unsafe_allow_html=True)

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []

st.markdown("""
<div style="margin-bottom: 1.4rem;">
    <div style="font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; letter-spacing: 0.1em; text-transform: uppercase; color: #D98B3D; margin-bottom: 6px;">TechRetail Solutions</div>
    <div style="font-size: 1.9rem; font-weight: 600; color: #EDEAE3; line-height: 1.2;">Data Analyst</div>
    <div style="font-size: 0.95rem; color: #8B92A0; margin-top: 4px;">Ask about sales, forecasts, or your uploaded reports — plain language in, the right answer out.</div>
</div>
""", unsafe_allow_html=True)

with st.expander("What this does + how it works", expanded=False):
    st.markdown("""
<div style="font-family: 'IBM Plex Sans', sans-serif; padding: 4px 0 12px 0;">

<p style="color: #8B92A0; font-size: 0.95rem; line-height: 1.7; margin-bottom: 24px; max-width: 720px;">
This is a multi-agent AI system that connects to a live sales database and your uploaded business reports.
Ask a question in plain language — it figures out what kind of question it is, routes it to the right specialist,
and returns a direct answer. No SQL knowledge needed, no manual report searching.
</p>

<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 24px;">

<div style="background: rgba(217,139,61,0.07); border: 1px solid rgba(217,139,61,0.25); border-radius: 10px; padding: 16px 18px;">
    <div style="font-family: 'IBM Plex Mono', monospace; font-size: 0.7rem; letter-spacing: 0.08em; text-transform: uppercase; color: #D98B3D; margin-bottom: 8px;">Live data</div>
    <div style="font-size: 0.92rem; font-weight: 600; color: #EDEAE3; margin-bottom: 6px;">Query the sales database</div>
    <div style="font-size: 0.85rem; color: #8B92A0; line-height: 1.6;">Ask about revenue, product rankings, category comparisons, quantities sold, or any filter — answered directly from the live database.</div>
    <div style="margin-top: 12px; font-size: 0.78rem; color: #6B7180; font-style: italic;">"Which category made the most revenue in January?"</div>
</div>

<div style="background: rgba(111,162,135,0.07); border: 1px solid rgba(111,162,135,0.25); border-radius: 10px; padding: 16px 18px;">
    <div style="font-family: 'IBM Plex Mono', monospace; font-size: 0.7rem; letter-spacing: 0.08em; text-transform: uppercase; color: #6FA287; margin-bottom: 8px;">From report</div>
    <div style="font-size: 0.92rem; font-weight: 600; color: #EDEAE3; margin-bottom: 6px;">Search uploaded reports</div>
    <div style="font-size: 0.85rem; color: #8B92A0; line-height: 1.6;">Upload one or more PDF reports. Ask questions across all of them at once — answers are sourced and attributed per document.</div>
    <div style="margin-top: 12px; font-size: 0.78rem; color: #6B7180; font-style: italic;">"What did the TechRetail report say about customer retention?"</div>
</div>

<div style="background: rgba(91,133,170,0.07); border: 1px solid rgba(91,133,170,0.25); border-radius: 10px; padding: 16px 18px;">
    <div style="font-family: 'IBM Plex Mono', monospace; font-size: 0.7rem; letter-spacing: 0.08em; text-transform: uppercase; color: #5B85AA; margin-bottom: 8px;">Forecast</div>
    <div style="font-size: 0.92rem; font-weight: 600; color: #EDEAE3; margin-bottom: 6px;">Predict what comes next</div>
    <div style="font-size: 0.85rem; color: #8B92A0; line-height: 1.6;">Revenue forecasting trained on historical sales patterns. The more months of data in the database, the more reliable the prediction.</div>
    <div style="margin-top: 12px; font-size: 0.78rem; color: #6B7180; font-style: italic;">"Predict next month's revenue."</div>
</div>

<div style="background: rgba(193,124,116,0.07); border: 1px solid rgba(193,124,116,0.25); border-radius: 10px; padding: 16px 18px;">
    <div style="font-family: 'IBM Plex Mono', monospace; font-size: 0.7rem; letter-spacing: 0.08em; text-transform: uppercase; color: #C17C74; margin-bottom: 8px;">Chart</div>
    <div style="font-size: 0.92rem; font-weight: 600; color: #EDEAE3; margin-bottom: 6px;">Visualize your data</div>
    <div style="font-size: 0.85rem; color: #8B92A0; line-height: 1.6;">Request any chart — the system picks the right type automatically. Bar for comparisons, line for trends over time, pie for proportions.</div>
    <div style="margin-top: 12px; font-size: 0.78rem; color: #6B7180; font-style: italic;">"Show me the monthly revenue trend."</div>
</div>

</div>

<div style="background: #161B24; border: 1px solid #262C38; border-radius: 10px; padding: 16px 20px;">
    <div style="font-family: 'IBM Plex Mono', monospace; font-size: 0.7rem; letter-spacing: 0.08em; text-transform: uppercase; color: #8B92A0; margin-bottom: 10px;">How it works</div>
    <div style="display: flex; gap: 10px; align-items: center; flex-wrap: wrap;">
        <div style="font-size: 0.85rem; color: #EDEAE3; background: #1A2029; border: 1px solid #2E3645; border-radius: 6px; padding: 6px 12px;">Your question</div>
        <div style="color: #3E4654; font-size: 1rem;">→</div>
        <div style="font-size: 0.85rem; color: #EDEAE3; background: #1A2029; border: 1px solid #2E3645; border-radius: 6px; padding: 6px 12px;">Supervisor agent routes it</div>
        <div style="color: #3E4654; font-size: 1rem;">→</div>
        <div style="font-size: 0.85rem; color: #EDEAE3; background: #1A2029; border: 1px solid #2E3645; border-radius: 6px; padding: 6px 12px;">Right specialist runs</div>
        <div style="color: #3E4654; font-size: 1rem;">→</div>
        <div style="font-size: 0.85rem; color: #EDEAE3; background: #1A2029; border: 1px solid #2E3645; border-radius: 6px; padding: 6px 12px;">Answer returned</div>
    </div>
    <div style="margin-top: 12px; font-size: 0.82rem; color: #6B7180; line-height: 1.6;">
        Built on LangGraph with a Supervisor–Agent architecture. Each conversation is remembered — ask follow-up questions naturally without repeating context. Past questions are stored and semantically searched, so related prior analyses surface automatically.
    </div>
</div>

</div>
""", unsafe_allow_html=True)


with st.sidebar:
    st.subheader("Add a report")
    uploaded_file = st.file_uploader("Choose a PDF", type=["pdf"], label_visibility="collapsed")
    if uploaded_file is not None:
        if st.button("Add report", use_container_width=True):
            os.makedirs("data/uploads", exist_ok=True)
            filepath = os.path.join("data/uploads", uploaded_file.name)
            with open(filepath, "wb") as f:
                f.write(uploaded_file.getbuffer())

            doc_name = uploaded_file.name.replace(".pdf", "")
            response = requests.post(
                f"{API_URL}/ingest-pdf",
                params={"filepath": filepath, "doc_name": doc_name}
            )
            if response.status_code == 200:
                count = response.json().get("chunks", 0)
                st.success(f"'{uploaded_file.name}' added — {count} sections indexed.")
            else:
                st.error(f"Couldn't add this report: {response.text}")

    st.divider()
    st.subheader("Reports available")
    try:
        docs_resp = requests.get(f"{API_URL}/documents")
        if docs_resp.status_code == 200:
            docs = docs_resp.json().get("documents", {})
            if docs:
                for name, count in docs.items():
                    st.caption(f"{name} · {count} sections")
            else:
                st.caption("No reports added yet — upload one to start asking about it.")
    except requests.exceptions.ConnectionError:
        st.caption("Backend not reachable.")

    st.divider()
    st.caption(f"Conversation · {st.session_state.session_id[:8]}")
    if st.button("New conversation", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("route"):
            st.markdown(route_badge(msg["route"]), unsafe_allow_html=True)
        if msg.get("chart"):
            st.plotly_chart(go.Figure(msg["chart"]), use_container_width=True)
        else:
            st.write(msg["content"])

question = st.chat_input("Ask about sales, forecasts, or your reports…")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    f"{API_URL}/agent",
                    json={"question": question, "session_id": st.session_state.session_id}
                )
                response.raise_for_status()
                data = response.json()
                route = data.get("route", "unknown")
                st.markdown(route_badge(route), unsafe_allow_html=True)

                if data.get("error"):
                    st.error(data["error"])
                    st.session_state.messages.append({"role": "assistant", "content": f"Error: {data['error']}", "route": route})

                elif route == "viz" and data.get("chart"):
                    st.plotly_chart(go.Figure(data["chart"]), use_container_width=True)
                    st.session_state.messages.append({"role": "assistant", "chart": data["chart"], "content": "", "route": route})

                elif route == "rag" and data.get("answer"):
                    st.write(data["answer"])
                    with st.expander("Sources"):
                        for src in data.get("result", []):
                            st.caption(f"**{src.get('source', 'unknown')}**")
                            st.caption(src.get("text", "")[:300] + "...")
                    st.session_state.messages.append({"role": "assistant", "content": data["answer"], "route": route})

                elif route == "ml" and data.get("result"):
                    result = data["result"]
                    if "predicted_revenue" in result:
                        answer = f"Predicted next month's revenue: ₹{result['predicted_revenue']:,.2f} (based on {result['based_on_months']} months of data)"
                    else:
                        answer = json.dumps(result)
                    st.write(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer, "route": route})

                elif route == "sql" and data.get("result") is not None:
                    st.dataframe(data["result"])
                    summary = f"Found {len(data['result'])} row(s) — see table above."
                    st.session_state.messages.append({"role": "assistant", "content": summary, "route": route})

                else:
                    st.write("No result returned.")
                    st.session_state.messages.append({"role": "assistant", "content": "No result returned.", "route": route})

                similar = data.get("similar_past_questions", [])
                if similar:
                    with st.expander("Related past questions"):
                        for mem in similar:
                            st.caption(f"{mem['past_question']} — {mem['timestamp']}")

            except requests.exceptions.ConnectionError:
                st.error(f"Couldn't reach the backend. Make sure the API is running at {API_URL}.")
            except Exception as e:
                st.error(f"Something went wrong: {e}")
