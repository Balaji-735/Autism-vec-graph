"""
Ablation study: Compare different configurations incrementally.
"""
import os
import sys
from typing import Dict
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from evaluation.models.baseline_llm import BaselineLLM
from evaluation.models.autvrag import AUTVRAG
from evaluation.models.autgrag import AUTGRAG
from evaluation.evaluators.qa_evaluator import QAEvaluator

class AblationEvaluator:
    def __init__(self, test_set_path: str = None, max_questions: int = None):
        self.qa_evaluator = QAEvaluator(test_set_path, max_questions=max_questions)
        self.test_set = self.qa_evaluator.test_set
    
    def run_evaluation(self) -> Dict:
        """Run ablation study."""
        print("Running Ablation Study...")
        
        # 1. LLM only
        print("  [1/3] Evaluating LLM only (no retrieval)...")
        baseline_results = self.qa_evaluator.evaluate_model(
            self.qa_evaluator.baseline, "LLM only (no retrieval)"
        )
        
        # 2. LLM + Vector RAG
        print("  [2/3] Evaluating + Vector RAG (AUTVRAG)...")
        autvrag_results = self.qa_evaluator.evaluate_model(
            self.qa_evaluator.autvrag, "+ Vector RAG (AUTVRAG)"
        )
        
        # 3. LLM + Full Graph RAG
        print("  [3/3] Evaluating + Full AUTGRAG...")
        autgrag_results = self.qa_evaluator.evaluate_model(
            self.qa_evaluator.autgrag, "+ Full AUTGRAG"
        )
        
        return {
            "configurations": [
                {
                    "name": "LLM only (no retrieval)",
                    "accuracy": baseline_results["accuracy"],
                },
                {
                    "name": "+ Vector RAG (AUTVRAG)",
                    "accuracy": autvrag_results["accuracy"],
                },
                {
                    "name": "+ Full AUTGRAG (final model)",
                    "accuracy": autgrag_results["accuracy"],
                },
            ],
            "detailed_results": {
                "baseline": baseline_results,
                "autvrag": autvrag_results,
                "autgrag": autgrag_results,
            }
        }

