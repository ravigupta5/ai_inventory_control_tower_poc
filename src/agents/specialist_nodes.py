import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.prebuilt import create_react_agent

from src.state.graph_state import AgentState
from src.tools.erp_sql_tools import check_inventory_level, run_demand_projection, check_obsolescence_status
from src.tools.vector_tools import scan_unstructured_logs
from src.agents.prompts import (
    DEMAND_INTELLIGENCE_PROMPT,
    LEAD_TIME_TRACKER_PROMPT,
    REPLENISHMENT_AGENT_PROMPT,
    FORECAST_ENGINE_PROMPT,
    OBSOLESCENCE_SCANNER_PROMPT,
    SYNTHESIZER_PROMPT
)

load_dotenv()
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# 1. Instantiate ReAct agents WITHOUT the static state_modifier
demand_agent = create_react_agent(llm, tools=[scan_unstructured_logs])
lead_time_agent = create_react_agent(llm, tools=[scan_unstructured_logs])
replenishment_agent = create_react_agent(llm, tools=[check_inventory_level])
# forecast_agent = create_react_agent(llm, tools=[run_demand_projection])
# Update this line:
forecast_agent = create_react_agent(llm, tools=[run_demand_projection, scan_unstructured_logs])
obsolescence_agent = create_react_agent(llm, tools=[check_obsolescence_status, scan_unstructured_logs])

# 2. Inject the dynamic prompt directly inside the Node Wrappers
def demand_intelligence_node(state: AgentState):
    prompt = SystemMessage(content=DEMAND_INTELLIGENCE_PROMPT.format(current_part_id=state["current_part_id"]))
    result = demand_agent.invoke({"messages": [prompt] + state["messages"]})
    return {"messages": [HumanMessage(content=f"Demand Intelligence Report: {result['messages'][-1].content}", name="Demand_Intelligence")]}

def lead_time_tracker_node(state: AgentState):
    prompt = SystemMessage(content=LEAD_TIME_TRACKER_PROMPT.format(current_part_id=state["current_part_id"]))
    result = lead_time_agent.invoke({"messages": [prompt] + state["messages"]})
    return {"messages": [HumanMessage(content=f"Lead Time Report: {result['messages'][-1].content}", name="Lead_Time_Tracker")]}

def replenishment_node(state: AgentState):
    prompt = SystemMessage(content=REPLENISHMENT_AGENT_PROMPT.format(current_part_id=state["current_part_id"]))
    result = replenishment_agent.invoke({"messages": [prompt] + state["messages"]})
    return {"messages": [HumanMessage(content=f"Replenishment Report: {result['messages'][-1].content}", name="Replenishment_Agent")]}

def forecast_engine_node(state: AgentState):
    prompt = SystemMessage(content=FORECAST_ENGINE_PROMPT.format(current_part_id=state["current_part_id"]))
    result = forecast_agent.invoke({"messages": [prompt] + state["messages"]})
    return {"messages": [HumanMessage(content=f"Forecast Engine Report: {result['messages'][-1].content}", name="Forecast_Engine")]}

def obsolescence_scanner_node(state: AgentState):
    prompt = SystemMessage(content=OBSOLESCENCE_SCANNER_PROMPT.format(current_part_id=state["current_part_id"]))
    result = obsolescence_agent.invoke({"messages": [prompt] + state["messages"]})
    return {"messages": [HumanMessage(content=f"Obsolescence Report: {result['messages'][-1].content}", name="Obsolescence_Scanner")]}

def synthesizer_node(state: AgentState):
    system_msg = SystemMessage(content=SYNTHESIZER_PROMPT)
    response = llm.invoke([system_msg] + state["messages"])
    return {"messages": [response]}



# import os
# from dotenv import load_dotenv
# from langchain_openai import ChatOpenAI
# from langchain_core.messages import SystemMessage, HumanMessage
# from langgraph.prebuilt import create_react_agent

# from src.state.graph_state import AgentState
# from src.tools.erp_sql_tools import check_inventory_level, run_demand_projection, check_obsolescence_status
# from src.tools.vector_tools import scan_unstructured_logs
# from src.agents.prompts import (
#     DEMAND_INTELLIGENCE_PROMPT,
#     LEAD_TIME_TRACKER_PROMPT,
#     REPLENISHMENT_AGENT_PROMPT,
#     FORECAST_ENGINE_PROMPT,
#     OBSOLESCENCE_SCANNER_PROMPT,
#     SYNTHESIZER_PROMPT
# )

# load_dotenv()
# llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# # Instead of binding static prompts, we create functions that inject the state variables
# def get_demand_prompt(state: AgentState): return SystemMessage(content=DEMAND_INTELLIGENCE_PROMPT.format(current_part_id=state["current_part_id"]))
# def get_lead_time_prompt(state: AgentState): return SystemMessage(content=LEAD_TIME_TRACKER_PROMPT.format(current_part_id=state["current_part_id"]))
# def get_replenishment_prompt(state: AgentState): return SystemMessage(content=REPLENISHMENT_AGENT_PROMPT.format(current_part_id=state["current_part_id"]))
# def get_forecast_prompt(state: AgentState): return SystemMessage(content=FORECAST_ENGINE_PROMPT.format(current_part_id=state["current_part_id"]))
# def get_obsolescence_prompt(state: AgentState): return SystemMessage(content=OBSOLESCENCE_SCANNER_PROMPT.format(current_part_id=state["current_part_id"]))

# # Instantiate ReAct agents using the dynamic state modifier functions
# demand_agent = create_react_agent(llm, tools=[scan_unstructured_logs], prompt=get_demand_prompt)
# lead_time_agent = create_react_agent(llm, tools=[scan_unstructured_logs], prompt=get_lead_time_prompt)
# replenishment_agent = create_react_agent(llm, tools=[check_inventory_level], prompt=get_replenishment_prompt)
# forecast_agent = create_react_agent(llm, tools=[run_demand_projection], prompt=get_forecast_prompt)
# obsolescence_agent = create_react_agent(llm, tools=[check_obsolescence_status, scan_unstructured_logs], prompt=get_obsolescence_prompt)

# # Node Wrappers
# def demand_intelligence_node(state: AgentState):
#     result = demand_agent.invoke(state)
#     return {"messages": [HumanMessage(content=f"Demand Intelligence Report: {result['messages'][-1].content}", name="Demand_Intelligence")]}

# def lead_time_tracker_node(state: AgentState):
#     result = lead_time_agent.invoke(state)
#     return {"messages": [HumanMessage(content=f"Lead Time Report: {result['messages'][-1].content}", name="Lead_Time_Tracker")]}

# def replenishment_node(state: AgentState):
#     result = replenishment_agent.invoke(state)
#     return {"messages": [HumanMessage(content=f"Replenishment Report: {result['messages'][-1].content}", name="Replenishment_Agent")]}

# def forecast_engine_node(state: AgentState):
#     result = forecast_agent.invoke(state)
#     return {"messages": [HumanMessage(content=f"Forecast Engine Report: {result['messages'][-1].content}", name="Forecast_Engine")]}

# def obsolescence_scanner_node(state: AgentState):
#     result = obsolescence_agent.invoke(state)
#     return {"messages": [HumanMessage(content=f"Obsolescence Report: {result['messages'][-1].content}", name="Obsolescence_Scanner")]}

# def synthesizer_node(state: AgentState):
#     messages = state["messages"]
#     system_msg = SystemMessage(content=SYNTHESIZER_PROMPT)
#     response = llm.invoke([system_msg] + messages)
#     return {"messages": [response]}