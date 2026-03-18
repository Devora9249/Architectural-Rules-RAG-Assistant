import gradio as gr

def launch_ui(query_engine):
    print("--- Launching Gradio Interface ---")

    def chat_logic(message, history):
        # 1. Get response from RAG
        response = query_engine.query(message)
        
        # 2. Format the response with source metadata
        # We use a set to avoid duplicate file names
        sources = set([node.metadata.get('file_name') for node in response.source_nodes])
        source_text = "\n\n📌 **Sources:** " + ", ".join(sources)
        
        return str(response) + source_text

    # Building the UI
    demo = gr.ChatInterface(
        fn=chat_logic,
        title="Agent Documentation RAG 🤖",
        description="Ask me anything about your agent tools and documentation.",
        # theme="soft",
        examples=["What is the microservices plan?", "how looks the basic function in the controller layer?"]
    )
    
    demo.launch(share=False) # Set to True if you want a public link