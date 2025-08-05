import os
import glob
from typing import List, Optional
from pathlib import Path

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.schema import Document


class PDFProcessor:
    def __init__(self, pdf_directory: str = "../pdfs", vector_db_path: str = "../vector_db"):
        # Convert to absolute paths
        if not os.path.isabs(pdf_directory):
            pdf_directory = os.path.join(os.path.dirname(__file__), pdf_directory)
        if not os.path.isabs(vector_db_path):
            vector_db_path = os.path.join(os.path.dirname(__file__), vector_db_path)
            
        self.pdf_directory = Path(pdf_directory)
        self.vector_db_path = Path(vector_db_path)
        
        print(f"PDF Directory: {self.pdf_directory.absolute()}")
        print(f"Vector DB Path: {self.vector_db_path.absolute()}")
        
        # Only initialize embeddings if OpenAI API key is present
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or api_key == "your_openai_api_key_here":
            print("⚠️  WARNING: OpenAI API key not configured!")
            print("   The chatbot will not work without a valid API key.")
            print("   Please run: cd backend && ./setup_api_key.sh")
            print("   Or manually set OPENAI_API_KEY in your .env file")
            raise ValueError("OpenAI API key not configured. Please set OPENAI_API_KEY in your .env file")
        
        self.embeddings = OpenAIEmbeddings()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=int(os.getenv("CHUNK_SIZE", 1000)),
            chunk_overlap=int(os.getenv("CHUNK_OVERLAP", 200)),
            length_function=len,
        )
        
    def load_pdfs(self) -> List[Document]:
        """Load all PDF files from the PDF directory."""
        documents = []
        pdf_files = glob.glob(str(self.pdf_directory / "*.pdf"))
        
        print(f"Found {len(pdf_files)} PDF files")
        
        for pdf_file in pdf_files:
            print(f"Processing: {pdf_file}")
            try:
                loader = PyPDFLoader(pdf_file)
                docs = loader.load()
                
                # Add source metadata
                for doc in docs:
                    doc.metadata["source"] = os.path.basename(pdf_file)
                
                documents.extend(docs)
            except Exception as e:
                print(f"Error processing {pdf_file}: {str(e)}")
                
        return documents
    
    def create_vector_store(self, documents: List[Document]) -> Chroma:
        """Create or update the vector store with documents."""
        # Split documents into chunks
        texts = self.text_splitter.split_documents(documents)
        print(f"Created {len(texts)} text chunks")
        
        # Create or load vector store
        vector_store = Chroma.from_documents(
            documents=texts,
            embedding=self.embeddings,
            persist_directory=str(self.vector_db_path)
        )
        
        return vector_store
    
    def load_existing_vector_store(self) -> Optional[Chroma]:
        """Load existing vector store if it exists."""
        if self.vector_db_path.exists():
            try:
                vector_store = Chroma(
                    persist_directory=str(self.vector_db_path),
                    embedding_function=self.embeddings
                )
                return vector_store
            except Exception as e:
                print(f"Error loading existing vector store: {str(e)}")
                return None
        return None
    
    def get_vector_store_stats(self) -> dict:
        """Get statistics about the vector store."""
        try:
            vector_store = self.load_existing_vector_store()
            if vector_store is None:
                return {"error": "No vector store found"}
            
            # Get collection info
            collection = vector_store._collection
            count = collection.count()
            
            # Get sample documents to see what's in the store
            if count > 0:
                results = collection.peek(limit=5)
                sample_docs = []
                if results and 'documents' in results:
                    for i, doc in enumerate(results['documents']):
                        metadata = results['metadatas'][i] if 'metadatas' in results and i < len(results['metadatas']) else {}
                        sample_docs.append({
                            "content_preview": doc[:200] + "..." if len(doc) > 200 else doc,
                            "metadata": metadata
                        })
            else:
                sample_docs = []
            
            return {
                "total_documents": count,
                "collection_name": collection.name,
                "sample_documents": sample_docs,
                "vector_db_path": str(self.vector_db_path.absolute()),
                "pdf_directory": str(self.pdf_directory.absolute())
            }
        except Exception as e:
            return {"error": f"Error getting vector store stats: {str(e)}"}
    
    def search_vector_store(self, query: str, k: int = 5) -> dict:
        """Search the vector store with a query."""
        try:
            vector_store = self.load_existing_vector_store()
            if vector_store is None:
                return {"error": "No vector store found"}
            
            # Perform similarity search
            results = vector_store.similarity_search_with_score(query, k=k)
            
            search_results = []
            for doc, score in results:
                search_results.append({
                    "content": doc.page_content[:300] + "..." if len(doc.page_content) > 300 else doc.page_content,
                    "metadata": doc.metadata,
                    "similarity_score": float(score)
                })
            
            return {
                "query": query,
                "total_results": len(search_results),
                "results": search_results
            }
        except Exception as e:
            return {"error": f"Error searching vector store: {str(e)}"}
    
    def process_pdfs(self) -> Chroma:
        """Main method to process PDFs and create/update vector store."""
        # Try to load existing vector store
        vector_store = self.load_existing_vector_store()
        
        if vector_store is None:
            print("Creating new vector store...")
            documents = self.load_pdfs()
            if documents:
                vector_store = self.create_vector_store(documents)
                print("Vector store created successfully!")
            else:
                raise Exception("No PDF documents found to process")
        else:
            print("Loaded existing vector store")
            
        return vector_store
