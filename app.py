"""
Multi-Agent Workflow Studio
===========================
A visual workflow composer for LangGraph + AutoGen multi-agent systems.
Built with Streamlit — no API keys required.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import networkx as nx
from streamlit_agraph import agraph, Node, Edge, Config
import time
import random
import json
import hashlib
from datetime import datetime, timedelta

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="Multi-Agent Workflow Studio",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# PRE-BUILT AGENT LIBRARY
# ============================================================
AGENT_LIBRARY = {
    "Web Researcher": {
        "icon": "🌐",
        "type": "langgraph",
        "description": "Searches the web, summarizes articles, extracts facts.",
        "avg_tokens": 2400,
        "cost_per_1k": 0.003,
        "capabilities": ["search", "summarize", "cite"],
        "memory": ["short_term", "long_term"],
    },
    "SQL Analyst": {
        "icon": "🗄️",
        "type": "langgraph",
        "description": "Translates natural language to SQL, runs queries, visualizes results.",
        "avg_tokens": 1800,
        "cost_per_1k": 0.002,
        "capabilities": ["query", "analyze", "chart"],
        "memory": ["short_term"],
    },
    "Code Executor": {
        "icon": "💻",
        "type": "autogen",
        "description": "Writes and executes Python code in a sandboxed environment.",
        "avg_tokens": 3200,
        "cost_per_1k": 0.005,
        "capabilities": ["code_gen", "execute", "debug"],
        "memory": ["short_term", "episodic"],
    },
    "Email Writer": {
        "icon": "📧",
        "type": "langgraph",
        "description": "Drafts professional emails with tone control and templates.",
        "avg_tokens": 1200,
        "cost_per_1k": 0.0015,
        "capabilities": ["draft", "tone", "template"],
        "memory": ["long_term"],
    },
    "API Caller": {
        "icon": "🔌",
        "type": "autogen",
        "description": "Calls REST/GraphQL APIs with auth, retries, and schema validation.",
        "avg_tokens": 900,
        "cost_per_1k": 0.001,
        "capabilities": ["http", "auth", "parse"],
        "memory": ["short_term"],
    },
}

# ============================================================
# MARKETPLACE TEMPLATES
# ============================================================
MARKETPLACE = [
    {
        "name": "Customer Support Bot",
        "author": "@alice_ops",
        "version": "2.1.0",
        "rating": 4.8,
        "downloads": 12450,
        "price": "Free",
        "agents": ["Web Researcher", "Email Writer", "SQL Analyst"],
        "description": "End-to-end customer support with ticket triage and auto-reply.",
    },
    {
        "name": "Financial Report Generator",
        "author": "@data_team",
        "version": "1.4.2",
        "rating": 4.6,
        "downloads": 8920,
        "price": "$29/mo",
        "agents": ["SQL Analyst", "Code Executor", "Email Writer"],
        "description": "Pulls data, runs analysis, emails executive summary.",
    },
    {
        "name": "Competitive Intelligence",
        "author": "@growth_hq",
        "version": "3.0.1",
        "rating": 4.9,
        "downloads": 5340,
        "price": "$49/mo",
        "agents": ["Web Researcher", "API Caller", "Code Executor"],
        "description": "Monitors competitors, scrapes news, builds dashboards.",
    },
    {
        "name": "DevOps Incident Responder",
        "author": "@sre_ninjas",
        "version": "1.0.0",
        "rating": 4.7,
        "downloads": 2180,
        "price": "$99/mo",
        "agents": ["API Caller", "Code Executor", "Email Writer"],
        "description": "Detects incidents, runs diagnostics, notifies on-call.",
    },
]

# ============================================================
# SESSION STATE INITIALIZATION
# ============================================================
if "workflow_nodes" not in st.session_state:
    st.session_state.workflow_nodes = []
if "workflow_edges" not in st.session_state:
    st.session_state.workflow_edges = []
if "node_counter" not in st.session_state:
    st.session_state.node_counter = 0
if "execution_logs" not in st.session_state:
    st.session_state.execution_logs = []
if "memory_store" not in st.session_state:
    st.session_state.memory_store = {"short_term": {}, "long_term": {}, "episodic": {}}
if "hitl_queue" not in st.session_state:
    st.session_state.hitl_queue = []

# ============================================================
# SIDEBAR
# ============================================================
st.sidebar.title("🤖 Agent Studio")
st.sidebar.markdown("---")
section = st.sidebar.radio(
    "Navigate",
    [
        "🎨 Workflow Canvas",
        "🧩 Agent Builder",
        "📡 Execution Tracer",
        "🧠 Memory Layer",
        "💰 Cost Estimator",
        "🛒 Marketplace",
        "🚀 Deploy",
    ],
)
st.sidebar.markdown("---")
st.sidebar.caption("v1.0 · LangGraph + AutoGen")
st.sidebar.caption("Built with Streamlit")

# ============================================================
# HELPER FUNCTIONS
# ============================================================
def build_graph_visual():
    """Build agraph nodes/edges from session state."""
    nodes = []
    for n in st.session_state.workflow_nodes:
        color = "#4CAF50" if n["type"] == "langgraph" else "#2196F3"
        if n.get("hitl"):
            color = "#FF9800"
        nodes.append(
            Node(
                id=n["id"],
                label=f"{n['icon']} {n['name']}",
                size=28,
                color=color,
                shape="box",
            )
        )
    # Add start/end nodes if workflow exists
    if st.session_state.workflow_nodes:
        nodes.insert(0, Node(id="__start__", label="▶ START", size=22, color="#9E9E9E", shape="diamond"))
        nodes.append(Node(id="__end__", label="⏹ END", size=22, color="#9E9E9E", shape="diamond"))

    edges = []
    for e in st.session_state.workflow_edges:
        edges.append(
            Edge(
                source=e["source"],
                target=e["target"],
                label=e.get("condition", ""),
                animated=True,
            )
        )
    if st.session_state.workflow_nodes:
        first = st.session_state.workflow_nodes[0]["id"]
        last = st.session_state.workflow_nodes[-1]["id"]
        edges.insert(0, Edge(source="__start__", target=first))
        edges.append(Edge(source=last, target="__end__"))

    return nodes, edges


def estimate_cost():
    """Estimate total cost for current workflow."""
    total_tokens = 0
    total_cost = 0.0
    for n in st.session_state.workflow_nodes:
        agent = AGENT_LIBRARY.get(n["name"], {})
        tokens = agent.get("avg_tokens", 1000)
        cost_rate = agent.get("cost_per_1k", 0.002)
        total_tokens += tokens
        total_cost += (tokens / 1000) * cost_rate
    return total_tokens, total_cost


# ============================================================
# SECTION: WORKFLOW CANVAS
# ============================================================
if section == "🎨 Workflow Canvas":
    st.title("🎨 Workflow Canvas")
    st.markdown("Drag agents from the library, connect them with edges, and define data flow.")

    col_left, col_right = st.columns([1, 2])

    with col_left:
        st.subheader("📚 Agent Library")
        for name, meta in AGENT_LIBRARY.items():
            with st.container():
                st.markdown(f"### {meta['icon']} {name}")
                st.caption(f"`{meta['type']}` · {meta['description']}")
                if st.button(f"➕ Add {name}", key=f"add_{name}", use_container_width=True):
                    st.session_state.node_counter += 1
                    new_id = f"node_{st.session_state.node_counter}"
                    st.session_state.workflow_nodes.append(
                        {
                            "id": new_id,
                            "name": name,
                            "icon": meta["icon"],
                            "type": meta["type"],
                            "hitl": False,
                        }
                    )
                    # Auto-chain to previous node
                    if len(st.session_state.workflow_nodes) > 1:
                        prev = st.session_state.workflow_nodes[-2]["id"]
                        st.session_state.workflow_edges.append(
                            {"source": prev, "target": new_id, "condition": ""}
                        )
                    st.rerun()

        st.markdown("---")
        st.subheader("⚙️ Edge Conditions")
        if st.session_state.workflow_edges:
            for i, edge in enumerate(st.session_state.workflow_edges):
                cond = st.text_input(
                    f"{edge['source']} → {edge['target']}",
                    value=edge.get("condition", ""),
                    key=f"cond_{i}",
                )
                st.session_state.workflow_edges[i]["condition"] = cond
        else:
            st.info("Add at least 2 agents to create edges.")

    with col_right:
        st.subheader("🕸️ Live Graph")
        if not st.session_state.workflow_nodes:
            st.info("Add agents from the library to build your workflow.")
        else:
            nodes, edges = build_graph_visual()
            config = Config(
                width=700,
                height=500,
                directed=True,
                physics=True,
                hierarchical=False,
                nodeHighlightBehavior=True,
                highlightColor="#F7A7A6",
                collapsible=True,
                nodeLabelProperty="label",
                linkLabelProperty="label",
            )
            agraph(nodes=nodes, edges=edges, config=config)

        st.markdown("---")
        st.subheader("🧑‍💼 Human-in-the-Loop")
        if st.session_state.workflow_nodes:
            for i, n in enumerate(st.session_state.workflow_nodes):
                hitl = st.checkbox(
                    f"{n['icon']} {n['name']} — require approval",
                    value=n.get("hitl", False),
                    key=f"hitl_{i}",
                )
                st.session_state.workflow_nodes[i]["hitl"] = hitl

        st.markdown("---")
        if st.session_state.workflow_nodes:
            if st.button("🗑️ Clear Workflow", use_container_width=True):
                st.session_state.workflow_nodes = []
                st.session_state.workflow_edges = []
                st.session_state.node_counter = 0
                st.rerun()

# ============================================================
# SECTION: AGENT BUILDER
# ============================================================
elif section == "🧩 Agent Builder":
    st.title("🧩 Agent Builder")
    st.markdown("Configure agents powered by **LangGraph** (state machines) or **AutoGen** (multi-agent teams).")

    tab1, tab2 = st.tabs(["📦 Pre-built Library", "🛠️ Custom Agent"])

    with tab1:
        for name, meta in AGENT_LIBRARY.items():
            with st.expander(f"{meta['icon']} {name} — {meta['type'].upper()}", expanded=False):
                st.write(meta["description"])
                st.markdown(f"**Framework:** `{meta['type']}`")
                st.markdown(f"**Avg tokens/step:** {meta['avg_tokens']:,}")
                st.markdown(f"**Cost per 1K tokens:** ${meta['cost_per_1k']}")
                st.markdown(f"**Capabilities:** {', '.join(meta['capabilities'])}")
                st.markdown(f"**Memory:** {', '.join(meta['memory'])}")

                # Simulate LangGraph state machine for langgraph agents
                if meta["type"] == "langgraph":
                    st.markdown("**State Machine (LangGraph):**")
                    states = ["INIT", "THINK", "ACT", "OBSERVE", "DECIDE"]
                    state_df = pd.DataFrame({"State": states, "Next": states[1:] + ["END"]})
                    st.dataframe(state_df, use_container_width=True, hide_index=True)
                else:
                    st.markdown("**AutoGen Team Roles:**")
                    roles = ["AssistantAgent", "UserProxyAgent", "CodeExecutor"]
                    st.markdown(" · ".join([f"`{r}`" for r in roles]))

    with tab2:
        with st.form("custom_agent_form"):
            name = st.text_input("Agent Name", placeholder="e.g., Data Cleaner")
            framework = st.selectbox("Framework", ["langgraph", "autogen"])
            desc = st.text_area("Description", placeholder="What does this agent do?")
            caps = st.text_input("Capabilities (comma-separated)", placeholder="parse, validate, transform")
            tokens = st.slider("Expected tokens/step", 200, 5000, 1500, step=100)
            submitted = st.form_submit_button("Create Agent", use_container_width=True)
            if submitted and name:
                st.success(f"✅ Agent '{name}' registered ({framework}).")
                st.json(
                    {
                        "name": name,
                        "framework": framework,
                        "description": desc,
                        "capabilities": [c.strip() for c in caps.split(",") if c.strip()],
                        "avg_tokens": tokens,
                    }
                )

# ============================================================
# SECTION: EXECUTION TRACER
# ============================================================
elif section == "📡 Execution Tracer":
    st.title("📡 Execution Tracer")
    st.markdown("WebSocket-style live log stream with per-step token usage.")

    col_run, col_clear = st.columns([1, 5])
    with col_run:
        run = st.button("▶ Run Workflow", use_container_width=True, type="primary")
    with col_clear:
        if st.button("🧹 Clear Logs"):
            st.session_state.execution_logs = []
            st.rerun()

    if run and st.session_state.workflow_nodes:
        st.session_state.execution_logs = []
        placeholder = st.empty()
        total_tokens = 0

        for i, node in enumerate(st.session_state.workflow_nodes):
            agent = AGENT_LIBRARY.get(node["name"], {})
            tokens_used = agent.get("avg_tokens", 1000) + random.randint(-300, 500)
            total_tokens += tokens_used
            latency = random.uniform(0.4, 1.8)

            log_entry = {
                "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
                "step": i + 1,
                "agent": f"{node['icon']} {node['name']}",
                "framework": node["type"],
                "tokens": tokens_used,
                "cumulative_tokens": total_tokens,
                "latency_s": round(latency, 2),
                "status": "RUNNING",
            }

            # Simulate HITL pause
            if node.get("hitl"):
                log_entry["status"] = "AWAITING_APPROVAL"
                st.session_state.execution_logs.append(log_entry)
                with placeholder.container():
                    st.warning(f"⏸️ Human approval required for **{node['name']}**")
                    st.dataframe(
                        pd.DataFrame(st.session_state.execution_logs),
                        use_container_width=True,
                        hide_index=True,
                    )
                approve = st.button("✅ Approve & Resume", key=f"approve_{i}")
                if approve:
                    log_entry["status"] = "APPROVED"
                    st.session_state.execution_logs[-1] = log_entry
                    st.session_state.hitl_queue.append(node["name"])
                else:
                    st.stop()

            time.sleep(latency)
            log_entry["status"] = "OK"
            st.session_state.execution_logs.append(log_entry)

            with placeholder.container():
                st.dataframe(
                    pd.DataFrame(st.session_state.execution_logs),
                    use_container_width=True,
                    hide_index=True,
                )

        st.success(f"✅ Workflow completed · {total_tokens:,} tokens used")

    if st.session_state.execution_logs:
        df = pd.DataFrame(st.session_state.execution_logs)
        st.subheader("📊 Token Usage per Step")
        fig = px.bar(
            df,
            x="agent",
            y="tokens",
            color="framework",
            title="Tokens consumed by each agent",
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("⏱️ Latency per Step")
        fig2 = px.line(
            df,
            x="step",
            y="latency_s",
            markers=True,
            title="Execution latency (seconds)",
        )
        st.plotly_chart(fig2, use_container_width=True)
    elif not st.session_state.workflow_nodes:
        st.info("Build a workflow first in the Canvas tab.")

# ============================================================
# SECTION: MEMORY LAYER
# ============================================================
elif section == "🧠 Memory Layer":
    st.title("🧠 Agent Memory Layer")
    st.markdown("Three-tier memory: **short-term** (Redis), **long-term** (Pinecone/Weaviate), **episodic** (conversation history).")

    tab_st, tab_lt, tab_ep = st.tabs(["⚡ Short-Term (Redis)", "🗄️ Long-Term (Vector DB)", "📖 Episodic"])

    with tab_st:
        st.markdown("### ⚡ Short-Term Memory · Redis")
        st.caption("TTL-based key/value store for active conversation context.")
        col1, col2 = st.columns(2)
        with col1:
            key = st.text_input("Key", placeholder="user_123:context")
        with col2:
            value = st.text_input("Value", placeholder="Last query result...")
        if st.button("💾 Store"):
            if key:
                st.session_state.memory_store["short_term"][key] = {
                    "value": value,
                    "ttl": "3600s",
                    "stored_at": datetime.now().isoformat(),
                }
                st.success(f"Stored `{key}`")
        if st.session_state.memory_store["short_term"]:
            st.dataframe(
                pd.DataFrame.from_dict(st.session_state.memory_store["short_term"], orient="index"),
                use_container_width=True,
            )

    with tab_lt:
        st.markdown("### 🗄️ Long-Term Memory · Vector DB")
        st.caption("Semantic embeddings for retrieval (Pinecone / Weaviate).")
        doc = st.text_area("Document to embed", placeholder="Paste knowledge here...")
        provider = st.radio("Provider", ["Pinecone", "Weaviate"], horizontal=True)
        if st.button("🔗 Embed & Store"):
            if doc:
                vec_hash = hashlib.md5(doc.encode()).hexdigest()[:8]
                entry = {
                    "id": f"vec_{vec_hash}",
                    "provider": provider,
                    "snippet": doc[:120] + ("..." if len(doc) > 120 else ""),
                    "dimensions": 1536,
                    "stored_at": datetime.now().isoformat(),
                }
                st.session_state.memory_store["long_term"][entry["id"]] = entry
                st.success(f"Embedded as `{entry['id']}`")
        if st.session_state.memory_store["long_term"]:
            st.dataframe(
                pd.DataFrame.from_dict(st.session_state.memory_store["long_term"], orient="index"),
                use_container_width=True,
            )

    with tab_ep:
        st.markdown("### 📖 Episodic Memory")
        st.caption("Conversation episodes indexed by agent + timestamp.")
        agent_name = st.selectbox("Agent", list(AGENT_LIBRARY.keys()) + ["Custom"])
        episode = st.text_area("Episode", placeholder="What happened in this interaction?")
        if st.button("📝 Save Episode"):
            if episode:
                eid = f"ep_{len(st.session_state.memory_store['episodic']) + 1}"
                st.session_state.memory_store["episodic"][eid] = {
                    "agent": agent_name,
                    "summary": episode[:200],
                    "timestamp": datetime.now().isoformat(),
                }
                st.success(f"Episode `{eid}` saved")
        if st.session_state.memory_store["episodic"]:
            st.dataframe(
                pd.DataFrame.from_dict(st.session_state.memory_store["episodic"], orient="index"),
                use_container_width=True,
            )

# ============================================================
# SECTION: COST ESTIMATOR
# ============================================================
elif section == "💰 Cost Estimator":
    st.title("💰 Cost Estimator")
    st.markdown("Estimate LLM token cost **before** running your workflow.")

    if not st.session_state.workflow_nodes:
        st.info("Add agents to the workflow canvas to see cost estimates.")
    else:
        tokens, cost = estimate_cost()
        runs = st.slider("Expected monthly runs", 1, 10000, 100)
        total_monthly = cost * runs

        c1, c2, c3 = st.columns(3)
        c1.metric("Tokens / Run", f"{tokens:,}")
        c2.metric("Cost / Run", f"${cost:.4f}")
        c3.metric("Monthly Cost", f"${total_monthly:.2f}")

        breakdown = []
        for n in st.session_state.workflow_nodes:
            agent = AGENT_LIBRARY.get(n["name"], {})
            t = agent.get("avg_tokens", 1000)
            c = (t / 1000) * agent.get("cost_per_1k", 0.002)
            breakdown.append(
                {
                    "Agent": f"{n['icon']} {n['name']}",
                    "Framework": n["type"],
                    "Tokens": t,
                    "Cost ($)": round(c, 4),
                }
            )
        st.dataframe(pd.DataFrame(breakdown), use_container_width=True, hide_index=True)

        fig = px.pie(
            pd.DataFrame(breakdown),
            values="Cost ($)",
            names="Agent",
            title="Cost distribution by agent",
            hole=0.4,
        )
        st.plotly_chart(fig, use_container_width=True)

# ============================================================
# SECTION: MARKETPLACE
# ============================================================
elif section == "🛒 Marketplace":
    st.title("🛒 Workflow Marketplace")
    st.markdown("Share, sell, and version agent templates with community ratings.")

    tab_browse, tab_publish = st.tabs(["🔍 Browse", "📤 Publish"])

    with tab_browse:
        for tpl in MARKETPLACE:
            with st.container():
                cols = st.columns([3, 1, 1, 1])
                cols[0].markdown(f"### {tpl['name']}")
                cols[1].markdown(f"**{tpl['price']}**")
                cols[2].markdown(f"⭐ {tpl['rating']}")
                cols[3].markdown(f"📥 {tpl['downloads']:,}")
                st.caption(f"by {tpl['author']} · v{tpl['version']}")
                st.write(tpl["description"])
                st.markdown(f"**Agents:** {', '.join([f'`{a}`' for a in tpl['agents']])}")
                if st.button(f"📥 Install {tpl['name']}", key=f"install_{tpl['name']}"):
                    st.success(f"Installed `{tpl['name']}` v{tpl['version']} to your workspace.")
                st.divider()

    with tab_publish:
        with st.form("publish_form"):
            pname = st.text_input("Template Name")
            pver = st.text_input("Version", value="1.0.0")
            pprice = st.selectbox("Pricing", ["Free", "$9/mo", "$29/mo", "$49/mo", "$99/mo"])
            pdesc = st.text_area("Description")
            pagents = st.multiselect("Include Agents", list(AGENT_LIBRARY.keys()))
            submitted = st.form_submit_button("🚀 Publish Template", use_container_width=True)
            if submitted and pname:
                st.success(f"✅ `{pname}` v{pver} submitted for review.")

# ============================================================
# SECTION: DEPLOY
# ============================================================
elif section == "🚀 Deploy":
    st.title("🚀 One-Click Deployment")
    st.markdown("Export your workflow as a container or cloud function.")

    if not st.session_state.workflow_nodes:
        st.info("Build a workflow first.")
    else:
        target = st.radio(
            "Deployment Target",
            ["🐳 Docker Container", "λ AWS Lambda", "☸️ Kubernetes CronJob"],
            horizontal=True,
        )

        st.subheader("Generated Artifact")
        if "Docker" in target:
            artifact = """FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "main.py"]"""
            st.code(artifact, language="dockerfile")
            st.download_button(
                "⬇️ Download Dockerfile",
                artifact,
                file_name="Dockerfile",
                mime="text/plain",
            )
        elif "Lambda" in target:
            artifact = {
                "runtime": "python3.11",
                "handler": "main.handler",
                "timeout": 900,
                "memory": 1024,
                "environment": {"WORKFLOW": json.dumps([n["name"] for n in st.session_state.workflow_nodes])},
            }
            st.code(json.dumps(artifact, indent=2), language="json")
            st.download_button(
                "⬇️ Download lambda_config.json",
                json.dumps(artifact, indent=2),
                file_name="lambda_config.json",
                mime="application/json",
            )
        else:
            artifact = f"""apiVersion: batch/v1
kind: CronJob
metadata:
  name: agent-workflow
spec:
  schedule: "0 */6 * * *"
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: workflow
            image: agent-studio:latest
            env:
            - name: AGENTS
              value: "{','.join([n['name'] for n in st.session_state.workflow_nodes])}"
          restartPolicy: OnFailure"""
            st.code(artifact, language="yaml")
            st.download_button(
                "⬇️ Download cronjob.yaml",
                artifact,
                file_name="cronjob.yaml",
                mime="text/yaml",
            )

        if st.button("🚀 Deploy Now", type="primary", use_container_width=True):
            with st.spinner(f"Deploying to {target}..."):
                time.sleep(1.5)
            st.success(f"✅ Deployed successfully to {target}!")
            st.balloons()

# ============================================================
# FOOTER
# ============================================================
st.sidebar.markdown("---")
st.sidebar.markdown(
    """
    **Stack**
    - LangGraph · AutoGen
    - Redis · Pinecone · Weaviate
    - Streamlit · Plotly
    """
)