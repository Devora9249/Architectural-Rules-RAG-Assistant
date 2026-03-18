import os
from dotenv import load_dotenv
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.core import Settings
from llama_index.llms.cohere import Cohere

# Load environment variables
load_dotenv()

def configure_settings():
    """
    Sets up the global settings for the project.
    This configures Cohere as the primary embedding provider.
    """
    print("--- Configuring Global Settings ---")
    
    # Initialize Cohere
    # 1. set up the embedding model
    embed_model = CohereEmbedding(
        api_key=os.getenv("COHERE_API_KEY"),
        model_name="embed-multilingual-v3.0",
        input_type="search_document" # Optimized for indexing documents
    )
    
    # Assign to global Settings so every other file can use it automatically
    Settings.embed_model = embed_model

    # 2. set up the llm model
    Settings.llm = Cohere(
        api_key=os.getenv("COHERE_API_KEY"),
        model="command-r-08-2024",  # chat-style model; uses Cohere Chat API
        max_tokens=1024,
    )
    
    print("✅ System configured with Cohere embedding model")
    return embed_model

if __name__ == "__main__":
    configure_settings()