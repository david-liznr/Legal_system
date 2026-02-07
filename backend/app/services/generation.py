from typing import List, Dict
from app.core.config import settings

try:
    from openai import AzureOpenAI
except ImportError:
    AzureOpenAI = None

class GenerationService:
    def __init__(self):
        self.client = None
        if AzureOpenAI and settings.AZURE_OPENAI_API_KEY and settings.AZURE_OPENAI_ENDPOINT:
             self.client = AzureOpenAI(
                 api_key=settings.AZURE_OPENAI_API_KEY,
                 api_version=settings.AZURE_OPENAI_API_VERSION,
                 azure_endpoint=settings.AZURE_OPENAI_ENDPOINT
             )

    def generate_response(self, query: str, context_chunks: List[Dict]) -> str:
        """
        Generate answer using RAG context
        """
        # Construct context string
        context_text = "\n\n".join([
            f"Source ({c.get('metadata', {}).get('citation', 'Unknown')}): {c['text']}"
            for c in context_chunks
        ])
        
        prompt = f"""
        You are an expert Indian Legal AI Assistant. Answer the query based ONLY on the provided context.
        
        Context:
        {context_text}
        
        Query: {query}
        
        Answer:
        """
        
        if self.client:
            try:
                response = self.client.chat.completions.create(
                    model=settings.AZURE_DEPLOYMENT_NAME,
                    messages=[
                        {"role": "system", "content": "You are a helpful legal assistant."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.0
                )
                return response.choices[0].message.content
            except Exception as e:
                return f"Error communicating with Azure OpenAI: {str(e)}"
        
        # Stub response if no LLM configured
        return f"[STUB RESPONSE] Based on the {len(context_chunks)} provided legal documents, the answer to '{query}' is that..."

generation_service = GenerationService()
