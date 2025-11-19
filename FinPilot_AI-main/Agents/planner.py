
# planner.py
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage
from typing import TypedDict

class RouteOutput(TypedDict):
    route: str

llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    google_api_key="AIzaSyDPdcjrzOh-nDAnniQ1gipF5CGMKFBrwF8"
)

planner_prompt = ChatPromptTemplate.from_template("""
You are a planning agent that decides which specialist agent should handle a user query.

Available agents:
- license_agent: For company registration, permits, approvals, regulatory licensing
- tax_agent: For tax filing, GST, TDS, income tax, exemptions
- privacy_agent: For cybersecurity, data protection, compliance with privacy laws
- financial_agent: For NBFCs, loans, capital, investment, finance regulations

Only return one agent name exactly as listed above.
Query: {query}
Return JSON: {{ "route": "<agent_name>" }}
""")

planning_chain = planner_prompt | llm.with_structured_output(schema=RouteOutput)


def route_only(state):
    """Router that returns the updated state with routing information"""
    user_query = state["messages"][-1].content
    result = planning_chain.invoke({"query": user_query})
    print("🔍 Planning output:", result)
    
    # Return the full state with the route in __next__
    return {
        **state,
        "__next__": result["route"]  # This tells LangGraph where to route next
    }