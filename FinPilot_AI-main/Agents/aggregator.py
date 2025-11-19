from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableMap
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage

# 1. Initialize Gemini LLM
aggr_llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    google_api_key="AIzaSyDPdcjrzOh-nDAnniQ1gipF5CGMKFBrwF8"  # Replace with your actual key or load using os.getenv
)

# 2. Define aggregation prompt
aggregation_prompt = ChatPromptTemplate.from_template("""
You are a helpful assistant. The following is a response from a specialist agent
(e.g. tax, finance, privacy, licensing). Your job is to clean, clarify, and summarize it
into a well-written, final response for the user.

Agent Response:
{agent_answer}

Write the final answer clearly and professionally:
""")

# 3. Create LangGraph-compatible aggregation node
aggregation_chain = (
    RunnableMap({"agent_answer": lambda state: state["messages"][-1].content})
    | aggregation_prompt
    | aggr_llm
    | StrOutputParser()
    | (lambda output: {"messages": [HumanMessage(content=output)]})
)

# 4. Optional test
if __name__ == "__main__":
    test_state = {
        "messages": [HumanMessage(content="NBFCs must maintain a capital of INR 2 crore as per RBI guidelines.")]
    }
    final = aggregation_chain.invoke(test_state)
    print("\n🧾 Final Answer:\n", final["messages"][0].content)

