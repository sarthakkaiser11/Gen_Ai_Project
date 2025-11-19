import os
from langchain_community.tools.tavily_search import TavilySearchResults

##tavily tool created

os.environ["TAVILY_API_KEY"] = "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"
tavily_tool = TavilySearchResults(max_results=5)

##testing tavily tool
# query = "Minimum capital required to start a fintech NBFC in India"
# results = tavily_tool.run(query)
# print("Search Results:\n")
# print(results)


import os
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter

# ✅ Unique directory for this agent
persist_directory = "privacy_chroma_store"

# ✅ Only generate if not already stored
if not Path(persist_directory).exists() or not any(Path(persist_directory).glob("*")):
    print("🔁 Creating Privacy ChromaDB...")

    # Step 1: Load all Privacy PDFs
    pdf_paths = [
        "Agents/Privacy1.pdf", "Agents/Privacy2.pdf", "Agents/Privacy3.pdf",
        "Agents/Privacy4.pdf", "Agents/Privacy5.pdf", "Agents/Privacy6.pdf"
    ]
    all_docs = []
    for path in pdf_paths:
        loader = PyPDFLoader(path)
        docs = loader.load()
        all_docs.extend(docs)

    # Step 2: Split into chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    chunks = splitter.split_documents(all_docs)

    # Step 3: Embed and store
    embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    vectordb4 = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=persist_directory
    )
    vectordb4.persist()
    print("✅ Privacy ChromaDB successfully created and stored.")
else:
    print("✅ Loading existing Privacy ChromaDB...")
    embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vectordb4 = Chroma(
        persist_directory=persist_directory,
        embedding_function=embedding_model
    )

# vectordb4 is now ready to use as retriever


# query="What are the key components that must be included in an NBFC's Cyber Crisis Management Plan according to RBI guidelines?"
# result=vectordb4.similarity_search(query)
# result[0].page_content

# !pip install langchain-google-genai


from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains import create_retrieval_chain


llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key="AIzaSyCZtG17DlC-ZUzTTdNo_V0ce8qOGe6hk20")
#  Prompt Template
prompt = ChatPromptTemplate.from_template("""
Answer  the following question based on the provided context.
<context>
{context}
</context>
Question: {input}

""")

#  document chain
document_chain = create_stuff_documents_chain(llm, prompt)

# retriever from Chroma DB (already done)
retriever = vectordb4.as_retriever()


def rag_tool(query: str):
    retrieval_chain = create_retrieval_chain(retriever, document_chain)
    response = retrieval_chain.invoke({"input": query})
    return response['answer']

# query = "What are the key components that must be included in an NBFC's Cyber Crisis Management Plan according to RBI guidelines?"
# print("\n\u2728 RAG Tool Response:\n")
# print(rag_tool(query))

from langchain.tools import Tool
from langchain_community.tools.tavily_search import TavilySearchResults

tavily_tool = TavilySearchResults()

def hybrid_nbfc_tool(query: str):
    # Step 1: Try RAG tool
    rag_answer = rag_tool(query)

    # Step 2: Define common failure patterns
    fallback_phrases = [
        "no information",
        "not mentioned",
        "not provided",
        "cannot be answered",
        "no details available",
        "based on the provided text"
    ]

    # Step 3: Detect if RAG failed
    if (
        not rag_answer or
        len(rag_answer.strip()) < 40 or
        any(phrase in rag_answer.lower() for phrase in fallback_phrases)
    ):
        print("🔁 RAG did not find relevant answer. Falling back to Tavily.")
        # Step 4: Use Tavily as fallback
        return tavily_tool.invoke({"query": query})

    return rag_answer


tools = [
    Tool.from_function(
        func=hybrid_nbfc_tool,
        name="hybrid tool",
        description="Use for questions about NBFCs, RBI regulations, compliance, or privacy. Uses internal documents an tavily."
    )
]


from langchain_groq import ChatGroq

agent_llm = ChatGroq(model="qwen-qwq-32b", api_key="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")  # Replace with your Groq API Key

llm_with_tools=agent_llm.bind_tools(tools=tools)

llm_with_tools.invoke("What are the key components that must be included in an NBFC's Cyber Crisis Management Plan according to RBI guidelines?")

## State Schema
from typing_extensions import TypedDict
from langchain_core.messages import AnyMessage ## Human message or AI message
from typing import Annotated  ## labelling
from langgraph.graph.message import add_messages  ## Reducers in Langgraph

from Agents.schema import State


def tool_calling_llm(state: State):
    return {"messages": state["messages"] + [llm_with_tools.invoke(state["messages"])]}


from langgraph.graph import StateGraph, START
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.runnables import RunnableLambda
from typing import TypedDict


def privacy_agent_graph():
    builder = StateGraph(state_schema=State)

    builder.add_node("tool_calling_llm", tool_calling_llm)
    builder.add_node("tools", ToolNode(tools))
    builder.add_node("pass_through", RunnableLambda(lambda state: state))

    builder.set_entry_point("tool_calling_llm")

    builder.add_conditional_edges(
        "tool_calling_llm",
        tools_condition,
        {
            "tools": "tools",
            "default": "pass_through"
        }
    )
    builder.set_finish_point("pass_through")

    return builder.compile()
