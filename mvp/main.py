from config import configure_settings
from loader import load_agent_docs, create_nodes
from database import initialize_vector_store, get_existing_index 
from interface import launch_ui

configure_settings()

refresh_index = True 

if refresh_index:
    print("--- Refreshing Index: Loading and Uploading nodes ---")
    all_docs = load_agent_docs()
    if all_docs:
        all_nodes = create_nodes(all_docs)
        index = initialize_vector_store(all_nodes)
else:
    print("--- Connecting to existing index in Pinecone ---")
    index = get_existing_index()

if index:
    query_engine = index.as_query_engine(similarity_top_k=3)
    launch_ui(query_engine)