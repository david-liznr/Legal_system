
import sys
import os

# Ensure we can import modules from the same package
# In a real app, this would be handled by app structure or installed package
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.app.legal_processing.phase4_retrieval import HybridRetriever

class LegalQueryInterface:
    def __init__(self):
        self.retriever = HybridRetriever()

    def query(self, user_query):
        """
        Main entry point for user queries.
        """
        print(f"\nProcessing User Query: {user_query}")
        
        # 1. Retrieve
        results = self.retriever.hybrid_search(user_query)
        
        # 2. Format Response (LLM Generation usage would go here)
        response = self._generate_response(results, user_query)
        
        return response

    def _generate_response(self, results, query):
        """
        Simulate LLM RAG response generation.
        """
        if not results:
            return "No relevant legal provisions found."
            
        top_result = results[0]
        # In a real system, we'd feed `results` content to GPT-4 context
        return f"Based on knowledge base, the most relevant section is {top_result['id']}. This deals with the topic queried."

def main():
    interface = LegalQueryInterface()
    
    test_queries = [
        "What is the punishment for murder under BNS?",
        "Define 'act' in the context of the Sanhita."
    ]
    
    for q in test_queries:
        answer = interface.query(q)
        print(f"Answer: {answer}\n{'-'*30}")

if __name__ == "__main__":
    main()
