import streamlit as st
import graphviz
from langchain_core.messages import HumanMessage
import time

# Import your existing orchestrator
from src.graph.orchestrator import build_inventory_control_tower

# --- UI CONFIGURATION ---
st.set_page_config(page_title="AI Inventory Control Tower", layout="wide", page_icon="🏭")

st.markdown("""
<style>
    .stButton>button { font-weight: bold; }
    .status-card { border: 1px solid #ddd; border-radius: 8px; padding: 15px; text-align: center; background-color: #f8f9fa; }
    .status-idle { color: #6c757d; }
    .status-active { color: #0056b3; font-weight: bold; border-color: #0056b3; background-color: #e6f2ff;}
    .status-done { color: #198754; font-weight: bold; border-color: #198754; background-color: #d1e7dd;}
</style>
""", unsafe_allow_html=True)

# --- 1. THE STATIC MENTAL MODEL (FLOWCHART) ---
st.title("🏭 AI Inventory Control Tower")
st.markdown("### Architecture Mental Model")

with st.expander("View System Architecture", expanded=True):
    graph = graphviz.Digraph(engine='dot')
    graph.attr(rankdir='TB', size='10,5')
    
    # Core Nodes
    graph.node('U', 'User Trigger', shape='ellipse', style='filled', fillcolor='#e1f5fe')
    graph.node('S', 'AI Neural Supervisor\n(LangGraph Router)', shape='diamond', style='filled', fillcolor='#ffe0b2')
    
    # Agent Nodes
    agents = {
        'DI': 'Demand Intelligence',
        'LT': 'Lead Time Tracker',
        'RA': 'Replenishment Agent',
        'FE': 'Forecast Engine',
        'OS': 'Obsolescence Scanner'
    }
    for k, v in agents.items():
        graph.node(k, v, shape='box', style='filled', fillcolor='#c8e6c9', rounded='true')
        
    # Database Foundation
    graph.node('VDB', 'ChromaDB\n(Unstructured Vector Logs)', shape='cylinder', style='filled', fillcolor='#f3e5f5')
    graph.node('SQL', 'ERP SQLite\n(Structured Inventory)', shape='cylinder', style='filled', fillcolor='#fff9c4')
    
    # Connections
    graph.edge('U', 'S', label=' Part ID')
    for k in agents.keys(): graph.edge('S', k, dir='both')
        
    # DB Tool Capabilities
    graph.edge('DI', 'VDB', label=' RAG')
    graph.edge('LT', 'VDB', label=' RAG')
    graph.edge('OS', 'VDB', label=' RAG')
    graph.edge('FE', 'VDB', label=' RAG')
    
    graph.edge('RA', 'SQL', label=' Query')
    graph.edge('FE', 'SQL', label=' Query')
    graph.edge('OS', 'SQL', label=' Query')
    
    st.graphviz_chart(graph)

st.divider()

# --- 2. INPUT PANEL ---
st.markdown("### 🚀 Initiate Supply Chain Scan")
col1, col2 = st.columns([1, 3])
with col1:
    target_part = st.selectbox("Select Part ID to Investigate:", ["HYD-1032", "CONV-884", "ELEC-009"])
with col2:
    st.write("") 
    st.write("") 
    run_button = st.button(f"Initiate Multi-Agent Scan for {target_part}", type="primary")

st.divider()

# --- 3. DYNAMIC AGENT GRID ---
st.markdown("### 🧠 Live Agent Control Room")
agent_cols = st.columns(5)
agent_placeholders = {}

# Map the internal LangGraph Node names to UI configurations
agent_mapping = {
    "Demand_Intelligence": {"title": "Demand Intel", "icon": "📈", "col": 0, "db": "Vector RAG"},
    "Lead_Time_Tracker": {"title": "Lead Time", "icon": "⏳", "col": 1, "db": "Vector RAG"},
    "Replenishment_Agent": {"title": "Replenishment", "icon": "🛒", "col": 2, "db": "SQL ERP"},
    "Forecast_Engine": {"title": "Forecast Engine", "icon": "🔮", "col": 3, "db": "SQL + RAG"},
    "Obsolescence_Scanner": {"title": "Obsolescence", "icon": "⚠️", "col": 4, "db": "SQL + RAG"}
}

# Initialize Grid with Idle State
for agent_key, config in agent_mapping.items():
    with agent_cols[config["col"]]:
        agent_placeholders[agent_key] = st.empty()
        agent_placeholders[agent_key].markdown(f"""
            <div class='status-card status-idle'>
                <h4>{config['icon']} {config['title']}</h4>
                <p>💤 Idle</p>
            </div>
        """, unsafe_allow_html=True)

st.divider()

# --- 4. TELEMETRY CONSOLE ---
st.markdown("### 📡 Live Telemetry Stream")
telemetry_placeholder = st.empty()
telemetry_placeholder.code("[SYSTEM] Awaiting input...", language="bash")

# --- EXECUTION LOGIC ---
if run_button:
    telemetry_logs = [f"[SYSTEM] Initializing AI Neural Activity Monitor for Part: {target_part}..."]
    telemetry_placeholder.code("\n".join(telemetry_logs), language="bash")
    
    app = build_inventory_control_tower()
    
    initial_state = {
        "messages": [HumanMessage(content=f"System Alert: Initiate a full supply chain risk scan for part {target_part}. All specialist agents must report their findings.")],
        "current_part_id": target_part,
        "active_alerts": [],
        "next_agent": ""
    }
    config = {"configurable": {"thread_id": f"run_{target_part.lower()}"}}
    
    telemetry_logs.append(f"[ROUTER] Supervisor evaluating supply chain context...")
    telemetry_placeholder.code("\n".join(telemetry_logs), language="bash")
    
    final_output = ""
    
    # Stream the graph execution dynamically
    for output in app.stream(initial_state, config, stream_mode="updates"):
        for node_name, state_update in output.items():
            
            if node_name == "Supervisor":
                telemetry_logs.append(f"[ROUTER] Supervisor routing to next available specialist...")
                telemetry_placeholder.code("\n".join(telemetry_logs), language="bash")
                continue
                
            if node_name == "Synthesizer":
                telemetry_logs.append(f"[SYSTEM] All agents complete. Synthesizer generating final cross-correlated report...")
                telemetry_placeholder.code("\n".join(telemetry_logs), language="bash")
                if "messages" in state_update:
                    final_output = state_update["messages"][-1].content
                continue
                
            if node_name in agent_mapping:
                cfg = agent_mapping[node_name]
                
                # Update UI Grid: Flash Active State
                agent_placeholders[node_name].markdown(f"""
                    <div class='status-card status-active'>
                        <h4>{cfg['icon']} {cfg['title']}</h4>
                        <p>🛠️ Active: Querying {cfg['db']}</p>
                    </div>
                """, unsafe_allow_html=True)
                
                # Update Telemetry console
                telemetry_logs.append(f"[{cfg['title'].upper()}] Triggered {cfg['db']} Database Search | Filter applied: {target_part}")
                telemetry_placeholder.code("\n".join(telemetry_logs), language="bash")
                
                time.sleep(0.5) # Slight delay to let stakeholders process the visual flash
                
                # Update UI Grid: Mark Complete
                agent_placeholders[node_name].markdown(f"""
                    <div class='status-card status-done'>
                        <h4>{cfg['icon']} {cfg['title']}</h4>
                        <p>✅ Complete</p>
                    </div>
                """, unsafe_allow_html=True)
                
                telemetry_logs.append(f"[{cfg['title'].upper()}] Execution finished successfully. Yielding to Supervisor.")
                telemetry_placeholder.code("\n".join(telemetry_logs), language="bash")
                
    telemetry_logs.append("\n[SYSTEM] ORCHESTRATION COMPLETE.")
    telemetry_placeholder.code("\n".join(telemetry_logs), language="bash")
    
    # --- 5. EXECUTIVE DASHBOARD (FINAL OUTPUT) ---
    st.divider()
    st.markdown("### 📊 Executive Synthesis & Action Plan")
    
    # Parse the Markdown output into a clean two-column dashboard
    if "### Autonomous Action Execution Log" in final_output:
        parts = final_output.split("### Autonomous Action Execution Log")
        synthesis_text = parts[0].replace("### Root-Cause Synthesis of Compounding Risks", "").strip()
        action_text = parts[1].strip()
        
        col_synth, col_action = st.columns(2)
        with col_synth:
            st.info("**Root-Cause Synthesis**\n\n" + synthesis_text)
        with col_action:
            st.success("**Autonomous Action Execution Log**\n\n" + action_text)
            st.button("✅ Approve & Execute Actions in ERP", type="primary", use_container_width=True)
    else:
        # Fallback if LLM formatting changes slightly
        st.markdown(final_output)
        st.button("✅ Approve & Execute Actions in ERP", type="primary")