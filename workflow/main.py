import asyncio
from config import configure_settings
from database import get_existing_index
from workflow_manager import RAGWorkflow 
from interface import launch_ui 

async def main():
    # 1. טעינת הגדרות (Cohere)
    configure_settings()

    # 2. חיבור לאינדקס הקיים ב-Pinecone
    index = get_existing_index()

    if index:
        # 3. אתחול ה-Workflow
        workflow = RAGWorkflow(timeout=120)
        
        # הערה: בשלב זה אפשר להריץ בדיקה מהירה בטרמינל לפני ה-UI
        # result = await workflow.run(query="What is the project goal?", index=index)
        # print(result)

        # 4. הפעלת הממשק (שצריך לעבור התאמה קלה ל-Async)
        print("--- Launching Event-Driven Chat Interface ---")
        launch_ui(index, workflow) 
    else:
        print("Error: Could not connect to Pinecone.")

if __name__ == "__main__":
    asyncio.run(main())