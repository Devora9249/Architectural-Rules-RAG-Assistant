import asyncio
import json
import os
from config import configure_settings
from loader import load_agent_docs, create_nodes
from llama_index.core.program import LLMTextCompletionProgram
from llama_index.core import Settings
from Schema import ExtractionResult # מוודא שהקובץ קיים באותה תיקייה

async def build_structured_knowledge(nodes):
    print("--- 🧠 LLM is analyzing documentation nodes... ---")
    
    program = LLMTextCompletionProgram.from_defaults(
        output_cls=ExtractionResult,
        prompt_template_str=(
            "You are a technical architect. Review the documentation and extract coding rules.\n"
            "CRITICAL: If a code snippet (example) is provided in the text for a rule, you MUST extract it "
            "exactly as it appears into the 'code_example' field. Do not leave it null if there is an example.\n"
            "Context:\n{context_str}"
        ),
        llm=Settings.llm
    )

    # איחוד הטקסט
    full_context = "\n\n".join([n.get_content() for n in nodes])
    
    try:
        # הרצה
        structured_data = await program.acall(context_str=full_context)
        
        # שמירה
        with open("project_knowledge.json", "w", encoding="utf-8") as f:
            json.dump(structured_data.dict(), f, indent=4, ensure_ascii=False)
        
        print(f"✅ Success! Generated project_knowledge.json with {len(structured_data.extracted_rules)} rules.")
    except Exception as e:
        print(f"❌ Error during LLM extraction: {e}")

async def run_process():
    print("🚀 Starting Extraction Script...")
    configure_settings()
    
    print("📂 Loading documents...")
    docs = load_agent_docs()
    
    # סינון רק לקבצי ההוראות הרלוונטיים
    instruction_files = [
        'controller-instruction.md', 
        'service-instruction.md', 
        'repository-instructions.md', 
        'general-copilot-instructions.md'
    ]
    relevant_docs = [d for d in docs if d.metadata.get('file_name') in instruction_files]
    
    print(f"✂️ Creating nodes from {len(relevant_docs)} instruction files...")
    nodes = create_nodes(relevant_docs)
    
    if nodes:
        await build_structured_knowledge(nodes)
    else:
        print("⚠️ No relevant nodes found! Check your file names in the metadata.")

if __name__ == "__main__":
    asyncio.run(run_process())