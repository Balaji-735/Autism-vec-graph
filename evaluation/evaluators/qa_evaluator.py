"""
MultiMedQA-style evaluation: Measure accuracy on MCQ questions.
"""
import json
import os
import sys
from typing import List, Dict
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from evaluation.models.baseline_llm import BaselineLLM
from evaluation.models.autvrag import AUTVRAG
from evaluation.models.autgrag import AUTGRAG

class QAEvaluator:
    def __init__(self, test_set_path: str = None, max_questions: int = None):
        if test_set_path is None:
            test_set_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "data",
                "autism_qa_test_set.json"
            )
        
        with open(test_set_path, 'r') as f:
            full_test_set = json.load(f)
        
        # Limit to max_questions if specified
        if max_questions is not None and max_questions > 0:
            self.test_set = full_test_set[:max_questions]
            print(f"  Using {len(self.test_set)} questions from test set (limited from {len(full_test_set)})")
        else:
            self.test_set = full_test_set
        
        self.baseline = BaselineLLM()
        self.autvrag = AUTVRAG()
        self.autgrag = AUTGRAG()
    
    def extract_answer(self, response: str) -> str:
        """Extract answer letter (A/B/C/D) from LLM response."""
        response_upper = response.upper().strip()
        
        # Try explicit patterns first
        for letter in ['A', 'B', 'C', 'D']:
            patterns = [
                f"ANSWER: {letter}",
                f"ANSWER IS {letter}",
                f"THE ANSWER IS {letter}",
                f"OPTION {letter}",
                f"CHOICE {letter}",
                f"({letter})",
                f"[{letter}]",
            ]
            for pattern in patterns:
                if pattern in response_upper:
                    return letter
        
        # Fallback: look for single letter at end or beginning
        if len(response_upper) <= 3:
            for letter in ['A', 'B', 'C', 'D']:
                if response_upper == letter:
                    return letter
        
        # Last resort: find any single letter in the response
        for letter in ['A', 'B', 'C', 'D']:
            if response_upper.count(letter) == 1 and len(response_upper) < 50:
                # Check if it's likely the answer
                idx = response_upper.find(letter)
                if idx >= 0:
                    return letter
        
        return None
    
    def format_question(self, item: Dict) -> str:
        """Format question as prompt."""
        return f"""Question: {item['question']}

Options:
(A) {item['options']['A']}
(B) {item['options']['B']}
(C) {item['options']['C']}
(D) {item['options']['D']}

Answer with only the letter (A/B/C/D)."""
    
    def evaluate_model(self, model, model_name: str) -> Dict:
        """Evaluate a single model."""
        correct = 0
        total = len(self.test_set)
        results = []
        
        print(f"  Evaluating {model_name}...")
        for idx, item in enumerate(self.test_set):
            if (idx + 1) % 10 == 0:
                print(f"    Progress: {idx + 1}/{total}")
            
            question = self.format_question(item)
            try:
                answer, _, _ = model.query(question)
                predicted = self.extract_answer(answer)
                correct_answer = item['correct_answer']
                
                is_correct = (predicted == correct_answer)
                if is_correct:
                    correct += 1
                
                results.append({
                    "question_id": item.get("id", f"q{idx+1:03d}"),
                    "predicted": predicted,
                    "correct": correct_answer,
                    "is_correct": is_correct,
                    "raw_response": answer[:100] if answer else "",
                })
            except Exception as e:
                print(f"    Error on question {idx+1}: {e}")
                results.append({
                    "question_id": item.get("id", f"q{idx+1:03d}"),
                    "predicted": None,
                    "correct": item['correct_answer'],
                    "is_correct": False,
                    "error": str(e),
                })
        
        accuracy = (correct / total) * 100 if total > 0 else 0
        
        return {
            "model": model_name,
            "accuracy": accuracy,
            "correct": correct,
            "total": total,
            "results": results,
        }
    
    def run_evaluation(self) -> Dict:
        """Run evaluation on all models."""
        print("Running QA Evaluation...")
        
        baseline_results = self.evaluate_model(self.baseline, "No RAG")
        autvrag_results = self.evaluate_model(self.autvrag, "AUTVRAG")
        autgrag_results = self.evaluate_model(self.autgrag, "AUTGRAG")
        
        return {
            "baseline": baseline_results,
            "autvrag": autvrag_results,
            "autgrag": autgrag_results,
            "summary": {
                "No RAG": baseline_results["accuracy"],
                "AUTVRAG": autvrag_results["accuracy"],
                "AUTGRAG": autgrag_results["accuracy"],
            }
        }

