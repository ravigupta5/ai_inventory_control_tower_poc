# import sys
# import json
# import os
# from langchain_chroma import Chroma
# from langchain_openai import OpenAIEmbeddings
# from langchain_core.documents import Document

# # Match this exactly to your project structure
# CHROMA_DIR = r"C:\Users\msara\Documents\Projects\ABInBev\ai_inventory_control_tower_poc\data\processed\chroma_db"

# def main():
#     # Read the JSON payload piped in from NiFi
#     raw_data = sys.stdin.read()
    
#     try:
#         data = json.loads(raw_data)
#         text = data.get("text", "")
#         part_id = data.get("part_id", "UNKNOWN")
#         doc_type = data.get("document_type", "General Log")

#         if not text:
#             print("ERROR: No text provided in JSON payload.")
#             sys.exit(1)

#         # Initialize exact same file-based Chroma setup as your AI uses
#         embeddings = OpenAIEmbeddings()
#         db = Chroma(persist_directory=CHROMA_DIR, embedding_function=embeddings)

#         # Embed and insert the document
#         doc = Document(
#             page_content=text,
#             metadata={"part_id": part_id, "type": doc_type}
#         )
#         db.add_documents([doc])
        
#         print(f"SUCCESS: Ingested unstructured log for {part_id}")
        
#     except Exception as e:
#         print(f"FATAL ERROR: {str(e)}")
#         sys.exit(1)

# if __name__ == "__main__":
#     main()

import sys
import json
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document

# 1. Explicitly load your environment variables so OpenAI gets the API key
load_dotenv(r"C:\Users\msara\Documents\Projects\ABInBev\ai_inventory_control_tower_poc\.env")

# Ensure this path is correct
CHROMA_DIR = r"C:\Users\msara\Documents\Projects\ABInBev\ai_inventory_control_tower_poc\data\processed\chroma_db"

def main():
    raw_data = sys.stdin.read()
    
    try:
        data = json.loads(raw_data)
        text = data.get("text", "")
        part_id = data.get("part_id", "UNKNOWN")
        doc_type = data.get("document_type", "General Log")

        if not text:
            raise ValueError("No text provided in JSON payload.")

        # This will now succeed because the .env file is loaded
        embeddings = OpenAIEmbeddings()
        db = Chroma(persist_directory=CHROMA_DIR, embedding_function=embeddings)

        doc = Document(
            page_content=text,
            metadata={"part_id": part_id, "type": doc_type}
        )
        db.add_documents([doc])
        
        print(f"SUCCESS: Ingested unstructured log for {part_id}")
        
    except Exception as e:
        # 2. Print to standard error so NiFi can log it!
        print(f"FATAL ERROR: {str(e)}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()