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
persist_directory = "tax_chroma_store"

# ✅ Only generate if not already stored
if not Path(persist_directory).exists() or not any(Path(persist_directory).glob("*")):
    print("🔁 Creating Tax ChromaDB...")

    # Step 1: Load all Tax PDFs
    pdf_paths = ["Agents/Tax1.pdf", "Agents/Tax2.pdf"]
    all_docs = []
    for path in pdf_paths:
        loader = PyPDFLoader(path)
        docs = loader.load()
        all_docs.extend(docs)

    # Step 2: Split into chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = splitter.split_documents(all_docs)

    # Step 3: Embed and store
    embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    vectordb = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=persist_directory
    )
    vectordb.persist()
    print("✅ Tax ChromaDB successfully created and stored.")
else:
    print("✅ Loading existing Tax ChromaDB...")
    embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vectordb = Chroma(
        persist_directory=persist_directory,
        embedding_function=embedding_model
    )

# vectordb is now ready to use as retriever

# query="whic houseold income excluded from tax"
# result=vectordb.similarity_search(query)
# result[0].page_content

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains import create_retrieval_chain


llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key="AIzaSyDPdcjrzOh-nDAnniQ1gipF5CGMKFBrwF8")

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
retriever = vectordb.as_retriever()



def rag_tool(query: str):
    retrieval_chain = create_retrieval_chain(retriever, document_chain)
    response = retrieval_chain.invoke({"input": query})
    return response['answer']

# query = "What are Special provisions for computing income by way of royalties?"
# print("\n\u2728 RAG Tool Response:\n")
# print(rag_tool(query))

from langchain.tools import Tool
from langchain_community.tools.tavily_search import TavilySearchResults

tavily_tool = TavilySearchResults()

def hybrid_nbfc_tool(query: str):
    # Step 1: Try RAG tool
    rag_answer = rag_tool(query)

    # Step 2: Check if answer is empty or clearly weak
    fallback_phrases = [
        "This question cannot be answered from the given context.",
        "The provided text does not contain information",
        "I'm sorry, but I cannot find"
    ]

    if not rag_answer or any(phrase in rag_answer for phrase in fallback_phrases):
        print("🔁 Falling back to Tavily...")
        return tavily_tool.invoke({"query": query})

    return rag_answer




tools = [
    Tool.from_function(
        func=hybrid_nbfc_tool,
        name="hybrid tool",
        description="Use for questions about Tax . Uses internal documents and tavily."
    )
]



from langchain_groq import ChatGroq

agent_llm = ChatGroq(model="qwen-qwq-32b", api_key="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")  # Replace with your Groq API Key

agent_llm.invoke("What is AI")

llm_with_tools=agent_llm.bind_tools(tools=tools)

llm_with_tools.invoke("How are NBFCs required to manage their cash flow maturity buckets, and what is the standard format or method they need to follow?")


from langgraph.graph import StateGraph, START
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.runnables import RunnableLambda
from Agents.schema import State 

def tool_calling_llm(state: State):
    return {"messages": state["messages"] + [llm_with_tools.invoke(state["messages"])]}


def tax_agent_graph():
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