from langgraph.graph import StateGraph, END, START
from langchain_core.messages import HumanMessage
from Agents.planner import route_only
from Agents.aggregator import aggregation_chain
from Agents.financial_agent import financial_agent_graph
from Agents.tax_agent import tax_agent_graph
from Agents.liscenceagent import Liscence_agent_graph
from Agents.privacy_agent import privacy_agent_graph
from Agents.schema import State

def create_master_graph():
    """Factory function to create and return the compiled graph"""
    builder = StateGraph(state_schema=State)
    
    # Add all agent nodes
    builder.add_node("financial_agent", financial_agent_graph())
    builder.add_node("tax_agent", tax_agent_graph())
    builder.add_node("license_agent", Liscence_agent_graph())
    builder.add_node("privacy_agent", privacy_agent_graph())
    
    # Add aggregator node
    builder.add_node("aggregator", aggregation_chain)
    
    # Add router node
    builder.add_node("router", route_only)
    builder.set_entry_point("router")
    
    # Add conditional edges
    builder.add_conditional_edges(
        "router",
        lambda state: state.get("__next__"),
        {
            "financial_agent": "financial_agent",
            "tax_agent": "tax_agent",
            "license_agent": "license_agent",
            "privacy_agent": "privacy_agent"
        }
    )
    
    # Connect all agents to aggregator
    builder.add_edge("financial_agent", "aggregator")
    builder.add_edge("tax_agent", "aggregator")
    builder.add_edge("license_agent", "aggregator")
    builder.add_edge("privacy_agent", "aggregator")
    
    # Set finish point
    builder.set_finish_point("aggregator")
    
    return builder.compile()

# Create the graph instance once
master_graph = create_master_graph()

def run_master_graph(query: str):
    """Run the graph once with the given query"""
    messages = master_graph.invoke({"messages": [HumanMessage(content=query)]})
    return messages["messages"][-1].content