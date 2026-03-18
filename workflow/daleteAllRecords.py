import os
import ssl
from dotenv import load_dotenv
from pinecone import Pinecone

# Fix for SSL/NetFree issues
ssl._create_default_https_context = ssl._create_unverified_context
load_dotenv()

def flush_index():
    # Initialize connection
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index_name = "agent-docs-index"
    index = pc.Index(index_name)
    
    print(f"--- Cleaning all records from {index_name} ---")
    
    try:
        # This deletes ONLY the data, not the index itself
        index.delete(delete_all=True)
        print("✅ Success: All records deleted. Index is now empty and ready.")
    except Exception as e:
        print(f"❌ Error during flush: {e}")

if __name__ == "__main__":
    flush_index()