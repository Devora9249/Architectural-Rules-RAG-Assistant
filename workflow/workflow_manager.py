import json
import os
from urllib import response
from llama_index.core.workflow import (Workflow, step, Context, StartEvent, StopEvent, Event)
from llama_index.core.schema import NodeWithScore
from llama_index.core.response_synthesizers import get_response_synthesizer
from llama_index.postprocessor.cohere_rerank import CohereRerank
from llama_index.core import Settings
from llama_index.core.prompts import ChatMessage, MessageRole
from typing import List


# Custom Events for the Workflow
class RetrieverEvent(Event):
    """Event triggered after data is retrieved from Pinecone."""
    nodes: List[NodeWithScore] = []
    query: str

class StructuredDataEvent(Event):
    """Event triggered when the query is about coding rules/architecture (JSON)."""
    query: str
    rules: List[dict]

class ValidationEvent(Event):
    """Event triggered after the retrieved data passes validation."""
    nodes: List[NodeWithScore]
    query: str


class RAGWorkflow(Workflow):

    # @step
    # async def router(self, ctx: Context, ev: StartEvent) -> RetrieverEvent | StructuredDataEvent | StopEvent:
    #     """
    #     Step 1: The Router. 
    #     Decides if the user is asking about 'Rules' (JSON) or 'General Content' (Pinecone).
    #     """
    #     query = ev.get("query")
    #     index = ev.get("index")
        
    #     if not query: 
    #         return StopEvent(result={"response": "No query provided.", "sources": []})

    #     # Use the LLM to classify the intent
    #     selector_prompt = (
    #         f"Analyze the user query: '{query}'\n"
    #         "If the user asks about coding standards, rules, 'how to write' a specific layer, "
    #         "or architectural guidelines, reply with 'RULES'.\n"
    #         "Otherwise, reply with 'CONTENT'.\n"
    #         "Answer with one word only."
    #     )
        
    #     decision = str(Settings.llm.complete(selector_prompt)).strip().upper()
        
    #     # Path A: Structured Knowledge from JSON
    #     if "RULES" in decision:
    #         print(f"LOG: [Router] Target identified as RULES. Loading JSON...")
    #         try:
    #             with open("project_knowledge.json", "r", encoding="utf-8") as f:
    #                 data = json.load(f)
    #                 return StructuredDataEvent(query=query, rules=data.get("extracted_rules", []))
    #         except FileNotFoundError:
    #             print("LOG: [Router] project_knowledge.json not found! Falling back to Vector Search.")

    #     # Path B: Standard Vector RAG
    #     print(f"LOG: [Router] Target identified as CONTENT. Routing to Pinecone.")
    #     return RetrieverEvent(query=query, index=index)

    @step
    async def router(self, ctx: Context, ev: StartEvent) -> RetrieverEvent | StructuredDataEvent | StopEvent:
        """
        Step 1: The Router. 
        Decides if the user is asking about 'Rules' (JSON) or 'General Content' (Pinecone).
        """
        query = ev.get("query")
        index = ev.get("index")
        
        if not query: 
            return StopEvent(result={"response": "No query provided.", "sources": []})

        selector_prompt = (
            f"Analyze the user query: '{query}'\n"
            "If the user asks about coding standards, rules, 'how to write' a specific layer, "
            "or architectural guidelines, reply with 'RULES'.\n"
            "Otherwise, reply with 'CONTENT'.\n"
            "Answer with one word only (RULES or CONTENT)."
        )
        
        print("LOG: [Router] Classifying user intent...")
        response = await Settings.llm.achat([ChatMessage(role="user", content=selector_prompt)])
        decision = str(response.message.content).strip().upper()
        
        if "RULES" in decision:
            print(f"LOG: [Router] Target identified as RULES. Loading JSON...")
            try:
                with open("project_knowledge.json", "r", encoding="utf-8") as f:
                    data = json.load(f)
                    all_rules = data.get("extracted_rules", [])

                    # --- הוספת סינון חוקים רלוונטיים כאן ---
                    query_lower = query.lower()
                    
                    # מחפשים חוקים שה-Scope שלהם (למשל Controllers) מופיע בשאלה
                    relevant_rules = [
                        rule for rule in all_rules 
                        if rule['scope'].lower() in query_lower or query_lower in rule['scope'].lower()
                    ]

                    # אם מצאנו חוקים ספציפיים, נשלח רק אותם. 
                    # אם לא (שאלה כללית על חוקים), נשלח את הכל (או הגבלה של ה-10 הראשונים כדי למנוע Timeout).
                    final_rules = relevant_rules if relevant_rules else all_rules[:10]
                    
                    print(f"LOG: [Router] Found {len(final_rules)} relevant rules out of {len(all_rules)}.")
                    return StructuredDataEvent(query=query, rules=final_rules)
                    # --------------------------------------

            except FileNotFoundError:
                print("LOG: [Router] project_knowledge.json not found! Falling back to Vector Search.")

        print(f"LOG: [Router] Target identified as CONTENT. Routing to Pinecone.")
        return RetrieverEvent(query=query, index=index, nodes =[])

    # @step
    # async def generate_from_rules(self, ctx: Context, ev: StructuredDataEvent) -> StopEvent:
    #     """
    #     Step 2 (Path A): Processes the rules from the JSON and formats a technical answer.
    #     """
    #     print("LOG: [Generation] Synthesizing response from extracted JSON rules...")
        
    #     # Build context from the JSON data
    #     rules_context = ""
    #     for rule in ev.rules:
    #         rules_context += f"--- Rule: {rule['rule_action']} ({rule['rule_status']}) ---\n"
    #         rules_context += f"Scope: {rule['scope']}\n"
    #         rules_context += f"Justification: {rule['justification']}\n"
    #         if rule.get('code_example'):
    #             rules_context += f"Example Code:\n```csharp\n{rule['code_example']}\n```\n"
    #         rules_context += "\n"

    #     prompt = (
    #         f"You are a Senior Architect. Use the following project rules to answer the user's question.\n"
    #         f"If there is a code example in the rules, include it in your answer.\n\n"
    #         f"PROJECT RULES:\n{rules_context}\n"
    #         f"USER QUESTION: {ev.query}"
    #     )

    #     response = Settings.llm.complete(prompt)
        
    #     return StopEvent(result={
    #         "response": str(response),
    #         "sources": ["project_knowledge.json (Structured Extraction)"]
    #     })

    @step
    async def generate_from_rules(self, ctx: Context, ev: StructuredDataEvent) -> StopEvent:
        print("LOG: [Generation] Synthesizing response from extracted JSON rules...")
        
        # בניית הקונטקסט מתוך רשימת החוקים שהגיעה מה-Router
        rules_context = ""
        for rule in ev.rules:
            rules_context += f"--- Rule: {rule['rule_action']} ({rule['rule_status']}) ---\n"
            rules_context += f"Scope: {rule['scope']}\n"
            rules_context += f"Justification: {rule['justification']}\n"
            # הוספת דוגמת הקוד אם היא קיימת ב-JSON
            if rule.get('code_example'):
                rules_context += f"Example Code:\n```csharp\n{rule['code_example']}\n```\n"
            rules_context += "\n"

        prompt = (
            f"You are a Senior Architect. Use the following project rules to answer the user's question.\n"
            f"If there is a code example in the rules, include it in your answer.\n\n"
            f"PROJECT RULES:\n{rules_context}\n"
            f"USER QUESTION: {ev.query}"
        )

        response = await Settings.llm.achat([ChatMessage(role="user", content=prompt)])
        return StopEvent(result={
            "response": str(response.message.content),
            "sources": ["project_knowledge.json (Structured Extraction)"]
        })
    
    @step
    async def retrieve(self, ctx: Context, ev: RetrieverEvent) -> ValidationEvent:
        """
        Step 2: Pinecone Retrieval
        כאן הפונקציה מאזינה ל-RetrieverEvent שה-Router שלח.
        """
        print(f"LOG: [Retrieve] Searching Pinecone for: {ev.query}")
        
        # אנחנו מושכים את ה-index מתוך האירוע עצמו
        retriever = ev.index.as_retriever(similarity_top_k=3)
        nodes = retriever.retrieve(ev.query)
        
        if nodes:
            print(f"LOG: [Retrieve] Best Pinecone Score: {nodes[0].score:.4f}")
            
        return ValidationEvent(nodes=nodes, query=ev.query)

    @step
    async def validate(self, ctx: Context, ev: ValidationEvent) -> ValidationEvent | StopEvent:
        """Step 2: Simple score check based on Pinecone similarity."""
        if not ev.nodes or ev.nodes[0].score < 0.35: # סף נורמלי לחיפוש וקטורי
            print(f"LOG: [Validation] Score too low ({ev.nodes[0].score if ev.nodes else 0})")
            return StopEvent(result={"response": "I couldn't find reliable info.", "sources": []})
        
        return ev

    # @step
    # async def generate_from_rag(self, ctx: Context, ev: ValidationEvent) -> StopEvent:
    #         """
    #         Step 4 (Path B): Final response generation for general content.
    #         """
    #         print("LOG: [Generation] Synthesizing response from Pinecone context...")
            
    #         summarizer = get_response_synthesizer(response_mode="compact")
    #         response = summarizer.synthesize(query=ev.query, nodes=ev.nodes)
            
    #         sources = list(set([node.metadata.get('file_name') for node in ev.nodes]))
            
    #         return StopEvent(result={
    #             "response": str(response),
    #             "sources": sources
    #         })

    @step
    async def generate_from_rag(self, ctx: Context, ev: ValidationEvent) -> StopEvent:
        print("LOG: [Generation] Synthesizing response from Pinecone context...")
        
        # בניית הקונטקסט ידנית מה-Nodes
        context_text = "\n\n".join([n.node.get_content() for n in ev.nodes])
        
        prompt = (
            f"Context information is below.\n"
            f"---------------------\n"
            f"{context_text}\n"
            f"---------------------\n"
            f"Given the context information and not prior knowledge, "
            f"answer the query: {ev.query}\n"
        )
        
        response = await Settings.llm.achat([ChatMessage(role="user", content=prompt)])

        sources = list(set([node.metadata.get('file_name') for node in ev.nodes]))

        return StopEvent(result={
            "response": str(response.message.content),
            "sources": sources
        })