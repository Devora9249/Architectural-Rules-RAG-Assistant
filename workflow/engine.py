from llama_index.core import VectorStoreIndex

def create_query_engine(index):
    print("--- Creating Query Engine ---")

    system_prompt = (
    "You are a professional technical assistant for the development team.\n"
    "Your goal is to answer questions based ONLY on the provided documentation.\n"
    "If the answer is not in the documents, say that you don't know, don't try to make up an answer.\n"
    "Always provide a clear and structured response in English."
)
    
    # similarity_top_k=3 means it will fetch the 3 most relevant chunks
    # streaming=True can be used if you want a typewriter effect (optional)
    query_engine = index.as_query_engine(
        similarity_top_k=3,
        system_prompt=system_prompt
    )
    
    return query_engine

def ask_question(query_engine, question):
    """Utility function to run a query and print sources"""
    print(f"--- Querying: {question} ---")
    response = query_engine.query(question)
    
    # Logging the sources for debugging
    print("--- Sources found ---")
    for node in response.source_nodes:
        print(f"Source: {node.metadata.get('file_name')} | Score: {node.score:.4f}")
        
    return response