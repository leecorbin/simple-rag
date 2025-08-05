import os
from typing import List, Dict, Any
from dotenv import load_dotenv

from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain_openai import ChatOpenAI
from langchain.schema import BaseMessage, HumanMessage, AIMessage

from pdf_processor import PDFProcessor


class RAGChatbot:
    def __init__(self):
        load_dotenv()
        self.pdf_processor = PDFProcessor()
        self.vector_store = None
        self.chain = None
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="answer"
        )
        self.setup_chain()
    
    def setup_chain(self):
        """Initialize the RAG chain."""
        try:
            # Process PDFs and create/load vector store
            self.vector_store = self.pdf_processor.process_pdfs()
            
            # Initialize the language model
            llm = ChatOpenAI(
                temperature=0,
                model_name="gpt-3.5-turbo"
            )
            
            # Create the conversational retrieval chain
            self.chain = ConversationalRetrievalChain.from_llm(
                llm=llm,
                retriever=self.vector_store.as_retriever(search_kwargs={"k": 4}),
                memory=self.memory,
                return_source_documents=True,
                verbose=True
            )
            
            print("RAG Chatbot initialized successfully!")
            
        except Exception as e:
            print(f"Error initializing RAG chain: {str(e)}")
            raise e
    
    def chat(self, message: str) -> Dict[str, Any]:
        """Process a chat message and return response with sources."""
        if not self.chain:
            return {
                "answer": "Sorry, the chatbot is not properly initialized.",
                "sources": []
            }
        
        try:
            # Get response from the chain
            result = self.chain({"question": message})
            
            # Extract source information and deduplicate
            sources = []
            seen_sources = set()  # Track (source, page) combinations
            if "source_documents" in result:
                for doc in result["source_documents"]:
                    source_file = doc.metadata.get("source", "Unknown")
                    page_num = doc.metadata.get("page", "Unknown")
                    source_key = (source_file, page_num)
                    
                    # Only add if we haven't seen this source+page combination
                    if source_key not in seen_sources:
                        seen_sources.add(source_key)
                        sources.append({
                            "content": doc.page_content[:200] + "...",
                            "source": source_file,
                            "page": page_num
                        })
            
            return {
                "answer": result["answer"],
                "sources": sources
            }
            
        except Exception as e:
            print(f"Error processing chat message: {str(e)}")
            return {
                "answer": f"Sorry, I encountered an error: {str(e)}",
                "sources": []
            }
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get the conversation history."""
        history = []
        if self.memory.chat_memory.messages:
            for message in self.memory.chat_memory.messages:
                if isinstance(message, HumanMessage):
                    history.append({"type": "human", "content": message.content})
                elif isinstance(message, AIMessage):
                    history.append({"type": "ai", "content": message.content})
        return history
    
    def clear_history(self):
        """Clear the conversation history."""
        self.memory.clear()
    
    def refresh_documents(self):
        """Refresh the vector store with new documents."""
        try:
            self.vector_store = self.pdf_processor.process_pdfs()
            if self.chain:
                self.chain.retriever = self.vector_store.as_retriever(search_kwargs={"k": 4})
            print("Documents refreshed successfully!")
            return True
        except Exception as e:
            print(f"Error refreshing documents: {str(e)}")
            return False
