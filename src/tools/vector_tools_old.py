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

def initialize_vector_store():
    """Initializes and populates ChromaDB with metadata-tagged documents."""
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    
    if CHROMA_DIR.exists():
        return Chroma(persist_directory=str(CHROMA_DIR), embedding_function=embeddings)
    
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
    vector_store = Chroma.from_documents(
        documents=docs, 
        embedding=embeddings, 
        persist_directory=str(CHROMA_DIR)
    )
    return vector_store

# @tool
# def scan_unstructured_logs(query: str, part_id: str) -> str:
#     """
#     Searches unstructured ERP logs, shipping manifests, and maintenance records.
#     YOU MUST PASS BOTH THE SEARCH QUERY AND THE TARGET PART ID (e.g., part_id='ELEC-009').
#     """
#     try:
#         db = initialize_vector_store()
        
#         # INDUSTRY STANDARD: Metadata Pre-Filtering
#         # The database drops all documents not matching 'part_id' BEFORE running similarity search
#         results = db.similarity_search(
#             query, 
#             k=3, 
#             filter={"part_id": part_id}
#         )
        
#         if not results:
#             return f"No relevant unstructured logs found for part {part_id}."
            
#         formatted_results = "\n---\n".join([f"Source: {doc.metadata.get('source', 'Unknown')}\n{doc.page_content}" for doc in results])
#         return formatted_results
#     except Exception as e:
#         return f"Vector search failed: {str(e)}"

@tool
def scan_unstructured_logs(query: str, part_id: str) -> str:
    """
    Searches unstructured ERP logs, shipping manifests, and maintenance records.
    YOU MUST PASS BOTH THE SEARCH QUERY AND THE TARGET PART ID (e.g., part_id='ELEC-009').
    """
    print(f"\n[DEBUG] Vector Tool triggered by agent. Part: {part_id} | Query: {query}")
    try:
        db = initialize_vector_store()
        
        # The database drops all documents not matching 'part_id' BEFORE running similarity search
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
        # HARD PRINT THE ERROR TO THE TERMINAL
        print("\n" + "!"*60)
        print(f"[CRITICAL FATAL ERROR IN VECTOR TOOL]")
        traceback.print_exc()
        print("!"*60 + "\n")
        
        return f"Vector search failed: {str(e)}"


# import os
# from pathlib import Path
# from langchain_core.tools import tool
# from langchain_chroma import Chroma
# from langchain_openai import OpenAIEmbeddings
# from langchain_community.document_loaders import DirectoryLoader, TextLoader
# from langchain_text_splitters import CharacterTextSplitter

# PROJECT_ROOT = Path(__file__).resolve().parents[2]
# DOCS_DIR = PROJECT_ROOT / "data" / "mock_documents"
# CHROMA_DIR = PROJECT_ROOT / "data" / "processed" / "chroma_db"

# def initialize_vector_store():
#     """Initializes and populates ChromaDB if it doesn't exist."""
#     embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    
#     # If the DB already exists, just connect to it
#     if CHROMA_DIR.exists():
#         return Chroma(persist_directory=str(CHROMA_DIR), embedding_function=embeddings)
    
#     print("Initializing ChromaDB for the first time...")
#     # Load all text files from the mock_documents directory
#     loader = DirectoryLoader(str(DOCS_DIR), glob="**/*.txt", loader_cls=TextLoader)
#     documents = loader.load()
    
#     # Split text into manageable chunks
#     text_splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
#     docs = text_splitter.split_documents(documents)
    
#     # Create and persist the database
#     vector_store = Chroma.from_documents(
#         documents=docs, 
#         embedding=embeddings, 
#         persist_directory=str(CHROMA_DIR)
#     )
#     return vector_store

# # @tool
# # def scan_unstructured_logs(query: str) -> str:
# #     """
# #     Searches unstructured ERP logs, shipping manifests, and maintenance records.
# #     Use this to find context about compounding risks, maintenance delays, or customs holds.
# #     """
# #     try:
# #         db = initialize_vector_store()
# #         results = db.similarity_search(query, k=2) # Get top 2 most relevant docs
        
# #         if not results:
# #             return "No relevant unstructured logs found."
            
# #         formatted_results = "\n---\n".join([f"Source: {doc.metadata.get('source', 'Unknown')}\n{doc.page_content}" for doc in results])
# #         return formatted_results
# #     except Exception as e:
# #         return f"Vector search failed: {str(e)}"

# @tool
# def scan_unstructured_logs(query: str, part_id: str) -> str:
#     """
#     Searches unstructured ERP logs, shipping manifests, and maintenance records.
#     YOU MUST PASS BOTH THE SEARCH QUERY AND THE TARGET PART ID (e.g., part_id='ELEC-009').
#     """
#     try:
#         db = initialize_vector_store()
#         # Fetch more documents initially to ensure we don't miss anything
#         results = db.similarity_search(query, k=4) 
        
#         # STRICT FILTER: Discard any documents that do not explicitly mention the part_id
#         valid_results = [doc for doc in results if part_id in doc.page_content]
        
#         if not valid_results:
#             return f"No unstructured logs found specifically mentioning {part_id}."
            
#         formatted_results = "\n---\n".join([f"Source: {doc.metadata.get('source', 'Unknown')}\n{doc.page_content}" for doc in valid_results])
#         return formatted_results
#     except Exception as e:
#         return f"Vector search failed: {str(e)}"