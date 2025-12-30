"""
Baseline LLM model without any RAG retrieval.
"""
from langchain_ollama import OllamaLLM
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

PROMPT_TEMPLATE = """
Answer the following question about autism based on your knowledge:

Question: {question}

Provide a clear and accurate answer.
"""

class BaselineLLM:
    def __init__(self, model_name: str = None):
        self.model_name = model_name or os.getenv("MODEL_NAME", "mistral")
        self.model = OllamaLLM(model=self.model_name)
    
    def query(self, question: str, **kwargs):
        """Query without any retrieval."""
        from langchain_core.prompts import ChatPromptTemplate
        prompt_template = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
        prompt = prompt_template.format(question=question)
        answer = self.model.invoke(prompt)
        return answer, [], None  # answer, sources, metrics

