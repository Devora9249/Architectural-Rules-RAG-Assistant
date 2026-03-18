import gradio as gr
import asyncio

def launch_ui(index, workflow):
    """
    Launches the Gradio interface integrated with the RAG Workflow.
    """
    print("LOG: [UI] Initializing Gradio ChatInterface...")

    async def chat_logic(message, history):
        """
        Async logic to handle user messages through the Event-Driven Workflow.
        """
        print(f"LOG: [UI] Received message: {message}")
        
        try:
            # Running the workflow with the provided index and query
            result = await workflow.run(query=message, index=index)
            
            response_text = result.get("response", "No response generated.")
            sources = result.get("sources", [])
            
            # Format the sources for display
            if sources:
                source_formatted = "\n\n📌 **Sources:** " + ", ".join(sources)
            else:
                source_formatted = ""

            return response_text + source_formatted
            
        except Exception as e:
            error_msg = f"An error occurred: {str(e)}"
            print(f"LOG: [UI] Error during workflow execution: {error_msg}")
            return error_msg

    # Create Gradio UI
    demo = gr.ChatInterface(
        fn=chat_logic,
        title="Agentic RAG - Event Driven 🤖",
        description="Ask about system specs, rules, and technical decisions.",
        examples=["What is the project structure?", "How looks the basic function in the controller layer?"]
    )
    
    print("LOG: [UI] Starting server...")
    demo.launch(share=False)