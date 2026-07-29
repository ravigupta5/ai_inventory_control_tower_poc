import os
import json
import traceback
from pathlib import Path
from langchain_core.tools import tool
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DOCS_DIR = PROJECT_ROOT / "data" / "mock_documents"
CHROMA_DIR = PROJECT_ROOT / "data" / "processed" / "chroma_db"

# --- SINGLETON DATABASE CONNECTION ---
_vector_store_instance = None

def get_vector_store():
    """Returns a shared, single instance of the ChromaDB client to prevent concurrency crashes."""
    global _vector_store_instance
    
    # If the database is already connected, return the existing connection
    if _vector_store_instance is not None:
        return _vector_store_instance
        
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    
    if CHROMA_DIR.exists():
        _vector_store_instance = Chroma(persist_directory=str(CHROMA_DIR), embedding_function=embeddings)
        return _vector_store_instance
    
    print("Initializing ChromaDB for the first time with Metadata Tags...")
    
    # Load the structured JSON manifest
    with open(DOCS_DIR / "unstructured_logs.json", "r") as f:
        logs_data = json.load(f)
        
    # Map the JSON into LangChain Document objects, attaching metadata
    docs = []
    for log in logs_data:
        doc = Document(
            page_content=log["text"],
            metadata={
                "part_id": log["part_id"],
                "source": log["source"]
            }
        )
        docs.append(doc)
    
    # Create and persist the database
    _vector_store_instance = Chroma.from_documents(
        documents=docs, 
        embedding=embeddings, 
        persist_directory=str(CHROMA_DIR)
    )
    return _vector_store_instance

@tool
def scan_unstructured_logs(query: str, part_id: str) -> str:
    """
    Searches unstructured ERP logs, shipping manifests, and maintenance records.
    YOU MUST PASS BOTH THE SEARCH QUERY AND THE TARGET PART ID (e.g., part_id='ELEC-009').
    """
    print(f"\n[DEBUG] Vector Tool triggered by agent. Part: {part_id} | Query: {query}")
    try:
        # Use the shared connection instead of booting a new one
        db = get_vector_store()
        
        results = db.similarity_search(
            query, 
            k=3, 
            filter={"part_id": part_id}
        )
        
        if not results:
            print(f"[DEBUG] Vector search completed successfully, but 0 documents matched the filter for {part_id}.")
            return f"No relevant unstructured logs found for part {part_id}."
            
        print(f"[DEBUG] Vector search successful! Found {len(results)} documents for {part_id}.")
        formatted_results = "\n---\n".join([f"Source: {doc.metadata.get('source', 'Unknown')}\n{doc.page_content}" for doc in results])
        return formatted_results
        
    except Exception as e:
        print("\n" + "!"*60)
        print(f"[CRITICAL FATAL ERROR IN VECTOR TOOL]")
        traceback.print_exc()
        print("!"*60 + "\n")
        return f"Vector search failed: {str(e)}"