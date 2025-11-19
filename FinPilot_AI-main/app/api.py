# api.py - Final version
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from Agents.mastergraph import run_master_graph

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development only
    allow_methods=["POST"],
    allow_headers=["*"],
)

class QueryInput(BaseModel):
    query: str

@app.post("/ask")
async def ask_question(input: QueryInput):
    try:
        response = run_master_graph(input.query)
        
        # Add debugging
        print(f"Raw response from master graph: {response}")
        
        if response == "__end__" or not response:
            return {
                "success": False,
                "message": "I couldn't process your request. Please try again.",
                "error": "Empty response from agent chain"
            }
            
        return {
            "success": True,
            "message": response,
            "error": None
        }
    except Exception as e:
        print(f"API Error: {str(e)}")
        return {
            "success": False,
            "message": "Sorry, I encountered an error processing your request.",
            "error": str(e)
        }