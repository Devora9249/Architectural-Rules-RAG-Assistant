from llama_index.core import SimpleDirectoryReader
from llama_index.core.node_parser import MarkdownNodeParser
import os

def load_agent_docs():
    base_path = "../.agents_documentation_rag"

    if not os.path.exists(base_path):
        print(f"Error: The folder {base_path} was not found!")
        return []
    
    print(f"--- Starting to scan: {base_path} ---")

    try:
        reader = SimpleDirectoryReader(
            input_dir=base_path, 
            recursive=True, 
            required_exts=[".md"],
            exclude_hidden=False  
        )
        
        documents = reader.load_data()
        
        if not documents:
            print("Warning: No .md files found in the folder.")
            return []

        for doc in documents:
            path = doc.metadata.get('file_path', '').lower()
            if '.cursor' in path:
                doc.metadata['agent_tool'] = 'cursor'
            elif '.claude' in path:
                doc.metadata['agent_tool'] = 'claude'
            else:
                doc.metadata['agent_tool'] = 'general_md'
            
            print(f"✅ Loaded successfully: {doc.metadata.get('file_name')} (Source: {doc.metadata['agent_tool']})")

        print(f"\n--- Loading complete: Total {len(documents)} documents ---")

        if documents:
            first_doc = documents[0]
            print("\n--- Data Preview ---")
            print(f"📄 File Name: {first_doc.metadata.get('file_name')}")
            print(f"Text preview (first 50 chars):")
            print(f"'{first_doc.get_content()[:50]}...' ")
            print(f"Full Metadata: {first_doc.metadata}")

        return documents

    except Exception as e:
        print(f"An error occurred during scanning: {e}")
        return []
    
def create_nodes(documents):
    print("--- Starting Chunking phase ---")
    
    parser = MarkdownNodeParser()
    nodes = parser.get_nodes_from_documents(documents)
    
    print(f"Successfully chunked {len(documents)} documents into {len(nodes)} Nodes.")
    
    if nodes:
        print("\n--- Node Example ---")
        print(f"Content: {nodes[0].get_content()[:100]}...")
        print(f"Metadata: {nodes[0].metadata}")
        
    return nodes

if __name__ == "__main__":
    docs = load_agent_docs()
    if docs:
        all_nodes = create_nodes(docs)