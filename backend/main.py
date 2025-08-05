from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
import os

from rag_chatbot import RAGChatbot

app = FastAPI(title="RAG Chatbot API")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3001"],  # React updated port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the chatbot
chatbot = None
initialization_error = None

@app.on_event("startup")
async def startup_event():
    global chatbot, initialization_error
    try:
        chatbot = RAGChatbot()
        print("Chatbot initialized successfully")
        initialization_error = None
    except Exception as e:
        error_msg = f"Error initializing chatbot: {str(e)}"
        print(error_msg)
        initialization_error = error_msg


class ChatMessage(BaseModel):
    message: str


class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]


@app.get("/")
async def root():
    return {"message": "RAG Chatbot API is running"}


@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(chat_message: ChatMessage):
    if not chatbot:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")
    
    try:
        response = chatbot.chat(chat_message.message)
        return ChatResponse(**response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/history")
async def get_history():
    if not chatbot:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")
    
    return chatbot.get_conversation_history()


@app.post("/clear-history")
async def clear_history():
    if not chatbot:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")
    
    chatbot.clear_history()
    return {"message": "History cleared"}


@app.post("/refresh-documents")
async def refresh_documents():
    if not chatbot:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")
    
    success = chatbot.refresh_documents()
    if success:
        return {"message": "Documents refreshed successfully"}
    else:
        raise HTTPException(status_code=500, detail="Failed to refresh documents")


@app.get("/health")
async def health_check():
    global initialization_error
    return {
        "status": "healthy" if chatbot is not None else "error",
        "chatbot_initialized": chatbot is not None,
        "initialization_error": initialization_error,
        "pdf_directory": "../pdfs",
        "vector_db_directory": "../vector_db"
    }


@app.get("/status")
async def get_detailed_status():
    """Get detailed status including vector store statistics."""
    if not chatbot:
        return {"error": "Chatbot not initialized", "initialization_error": initialization_error}
    
    try:
        # Get vector store stats
        stats = chatbot.pdf_processor.get_vector_store_stats()
        
        # Get PDF files in directory
        import glob
        pdf_files = glob.glob(str(chatbot.pdf_processor.pdf_directory / "*.pdf"))
        txt_files = glob.glob(str(chatbot.pdf_processor.pdf_directory / "*.txt"))
        
        return {
            "status": "operational",
            "vector_store": stats,
            "pdf_files_found": len(pdf_files),
            "txt_files_found": len(txt_files),
            "pdf_files": [os.path.basename(f) for f in pdf_files],
            "txt_files": [os.path.basename(f) for f in txt_files],
            "initialization_error": initialization_error
        }
    except Exception as e:
        return {"error": f"Error getting status: {str(e)}"}


@app.post("/search")
async def search_documents(query: ChatMessage):
    """Search the vector store directly to test retrieval."""
    if not chatbot:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")
    
    try:
        results = chatbot.pdf_processor.search_vector_store(query.message)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
