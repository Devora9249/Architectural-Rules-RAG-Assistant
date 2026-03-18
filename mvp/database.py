import os
from pinecone import Pinecone
from llama_index.vector_stores.pinecone import PineconeVectorStore
from llama_index.core import VectorStoreIndex, StorageContext

def initialize_vector_store(nodes):
    """
    Connects to Pinecone, converts nodes to embeddings, and stores them.
    """
    print("--- Initializing Pinecone Connection ---")
    
    # 1. Initialize Pinecone client
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    
    # 2. Connect to the specific index (Matching your screenshot)
    index_name = "agent-docs-index"
    pinecone_index = pc.Index(index_name)
    
    # 3. Setup the Pinecone Vector Store for LlamaIndex
    vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
    
    # 4. Create Storage Context
    # This tells LlamaIndex to use Pinecone instead of local memory
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    
    print(f"--- Starting Embedding & Indexing for {len(nodes)} nodes ---")
    print("Note: This step communicates with Cohere and Pinecone APIs...")

    
    # 5. Create the index
    try:
        index = VectorStoreIndex(
            nodes, 
            storage_context=storage_context
        )
        
        print(f"✅ Indexing successful: Data is now live in Pinecone index '{index_name}'")
        return index
    

    except Exception as e:
        print(f"❌ Error during indexing: {e}")
        return None


def get_existing_index():
    """Connects to Pinecone and returns the index object without uploading."""
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    pinecone_index = pc.Index("agent-docs-index")
    
    # Setup the Vector Store
    vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
    
    # Return the index from the vector store
    return VectorStoreIndex.from_vector_store(vector_store=vector_store)