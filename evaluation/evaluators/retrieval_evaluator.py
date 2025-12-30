"""
Retrieval effectiveness: MRR@5, Recall@10, Latency.
"""
import json
import time
import os
import sys
from typing import List, Dict
import numpy as np
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from evaluation.models.autvrag import AUTVRAG
from evaluation.models.autgrag import AUTGRAG

class RetrievalEvaluator:
    def __init__(self, ground_truth_path: str = None):
        if ground_truth_path is None:
            ground_truth_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "data",
                "retrieval_ground_truth.json"
            )
        
        with open(ground_truth_path, 'r') as f:
            self.ground_truth = json.load(f)
        
        self.autvrag = AUTVRAG()
        self.autgrag = AUTGRAG()
    
    def normalize_doc_id(self, doc_id: str) -> str:
        """Normalize document ID for comparison."""
        if not doc_id:
            return ""
        # Extract filename from path
        return os.path.basename(doc_id).lower().replace("\\", "/")
    
    def compute_mrr_at_k(self, retrieved_doc_ids: List[str], relevant_doc_ids: List[str], k: int = 5) -> float:
        """Compute MRR@k."""
        # Normalize all IDs
        retrieved_normalized = [self.normalize_doc_id(doc_id) for doc_id in retrieved_doc_ids[:k]]
        relevant_normalized = [self.normalize_doc_id(doc_id) for doc_id in relevant_doc_ids]
        
        for rank, doc_id in enumerate(retrieved_normalized, 1):
            if doc_id in relevant_normalized:
                return 1.0 / rank
        return 0.0
    
    def compute_recall_at_k(self, retrieved_doc_ids: List[str], relevant_doc_ids: List[str], k: int = 10) -> float:
        """Compute Recall@10."""
        # Normalize all IDs
        retrieved_set = set([self.normalize_doc_id(doc_id) for doc_id in retrieved_doc_ids[:k]])
        relevant_set = set([self.normalize_doc_id(doc_id) for doc_id in relevant_doc_ids])
        
        if not relevant_set:
            return 0.0
        
        intersection = retrieved_set & relevant_set
        return len(intersection) / len(relevant_set)
    
    def evaluate_model_retrieval(self, model, model_name: str) -> Dict:
        """Evaluate retrieval for a model."""
        mrr_scores = []
        recall_scores = []
        latencies = []
        
        print(f"  Evaluating {model_name} retrieval...")
        for idx, item in enumerate(self.ground_truth):
            if (idx + 1) % 5 == 0:
                print(f"    Progress: {idx + 1}/{len(self.ground_truth)}")
            
            query = item['query_text']
            relevant_doc_ids = item['relevant_doc_ids']
            
            # Measure latency
            start_time = time.time()
            try:
                retrieved_docs = model.retrieve_only(query, k=10)
                latency_ms = (time.time() - start_time) * 1000
                latencies.append(latency_ms)
                
                # Extract doc IDs
                retrieved_doc_ids = [doc.get('doc_id', '') for doc in retrieved_docs]
                
                # Compute metrics
                mrr = self.compute_mrr_at_k(retrieved_doc_ids, relevant_doc_ids, k=5)
                recall = self.compute_recall_at_k(retrieved_doc_ids, relevant_doc_ids, k=10)
                
                mrr_scores.append(mrr)
                recall_scores.append(recall)
            except Exception as e:
                print(f"    Error on query {idx+1}: {e}")
                mrr_scores.append(0.0)
                recall_scores.append(0.0)
                latencies.append(0.0)
        
        # Compute statistics
        latencies = np.array(latencies)
        
        return {
            "model": model_name,
            "mrr_at_5": float(np.mean(mrr_scores)),
            "recall_at_10": float(np.mean(recall_scores)),
            "median_latency_ms": float(np.median(latencies)),
            "p95_latency_ms": float(np.percentile(latencies, 95)),
        }
    
    def run_evaluation(self) -> Dict:
        """Run retrieval evaluation."""
        print("Running Retrieval Evaluation...")
        
        autvrag_results = self.evaluate_model_retrieval(self.autvrag, "AUTVRAG")
        autgrag_results = self.evaluate_model_retrieval(self.autgrag, "AUTGRAG")
        
        return {
            "autvrag": autvrag_results,
            "autgrag": autgrag_results,
        }

