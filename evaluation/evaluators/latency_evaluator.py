"""
Response latency and scalability evaluation.
"""
import time
import psutil
import numpy as np
import os
import sys
from typing import List, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from evaluation.models.autvrag import AUTVRAG
from evaluation.models.autgrag import AUTGRAG

class LatencyEvaluator:
    def __init__(self, test_queries: List[str] = None):
        if test_queries is None:
            # Default test queries covering various topics
            self.test_queries = [
                "What is autism?",
                "What are the symptoms of autism spectrum disorder?",
                "How is autism diagnosed?",
                "What treatments are available for autism?",
                "What is the difference between autism and ADHD?",
                "What are early signs of autism in children?",
                "What is applied behavior analysis?",
                "What are sensory processing issues in autism?",
                "How does autism affect social communication?",
                "What is the prevalence of autism?",
                "What are restricted and repetitive behaviors?",
                "What is neurodiversity?",
                "How is autism treated in adults?",
                "What are comorbidities of autism?",
                "What is the DSM-5 criteria for autism?",
                "What is early intervention for autism?",
                "What are communication challenges in autism?",
                "What is stimming?",
                "How does autism affect executive function?",
                "What is the autism spectrum?",
            ]
        else:
            self.test_queries = test_queries
        
        self.autvrag = AUTVRAG()
        self.autgrag = AUTGRAG()
    
    def measure_query_latency(self, model, query: str, n_runs: int = 5) -> Dict:
        """Measure end-to-end latency for a query."""
        latencies = []
        memory_usage = []
        
        for run in range(n_runs):
            process = psutil.Process()
            memory_before = process.memory_info().rss / 1024 / 1024
            
            start_time = time.time()
            try:
                answer, sources, metrics = model.query(query, return_metrics=True)
                end_time = time.time()
                
                memory_after = process.memory_info().rss / 1024 / 1024
                
                latency_ms = (end_time - start_time) * 1000
                latencies.append(latency_ms)
                memory_usage.append(memory_after)
            except Exception as e:
                print(f"    Error in run {run+1}: {e}")
                latencies.append(0.0)
                memory_usage.append(memory_before)
        
        if not latencies:
            return {
                "mean_latency_ms": 0.0,
                "median_latency_ms": 0.0,
                "p95_latency_ms": 0.0,
                "peak_memory_mb": 0.0,
            }
        
        return {
            "mean_latency_ms": float(np.mean(latencies)),
            "median_latency_ms": float(np.median(latencies)),
            "p95_latency_ms": float(np.percentile(latencies, 95)),
            "peak_memory_mb": float(np.max(memory_usage)),
        }
    
    def measure_throughput(self, model, n_parallel: int = 10, duration_sec: int = 60) -> float:
        """Measure queries per second under load."""
        completed = 0
        failed = 0
        start_time = time.time()
        
        def run_query(query):
            try:
                model.query(query)
                return True
            except Exception as e:
                print(f"    Query failed: {e}")
                return False
        
        print(f"    Running load test: {n_parallel} parallel requests for {duration_sec}s...")
        with ThreadPoolExecutor(max_workers=n_parallel) as executor:
            futures = []
            query_idx = 0
            
            while time.time() - start_time < duration_sec:
                query = self.test_queries[query_idx % len(self.test_queries)]
                futures.append(executor.submit(run_query, query))
                query_idx += 1
            
            for future in as_completed(futures):
                if future.result():
                    completed += 1
                else:
                    failed += 1
        
        elapsed = time.time() - start_time
        throughput = completed / elapsed if elapsed > 0 else 0
        print(f"    Completed: {completed}, Failed: {failed}, Throughput: {throughput:.2f} q/s")
        return throughput
    
    def evaluate_model(self, model, model_name: str) -> Dict:
        """Evaluate latency and scalability for a model."""
        print(f"  Evaluating {model_name}...")
        
        # Measure latency for each query
        all_latencies = []
        peak_memory = 0
        
        for idx, query in enumerate(self.test_queries):
            if (idx + 1) % 5 == 0:
                print(f"    Progress: {idx + 1}/{len(self.test_queries)}")
            result = self.measure_query_latency(model, query, n_runs=3)  # Reduced runs for speed
            all_latencies.append(result["median_latency_ms"])
            peak_memory = max(peak_memory, result["peak_memory_mb"])
        
        # Measure throughput (reduced duration for faster evaluation)
        throughput = self.measure_throughput(model, n_parallel=5, duration_sec=30)
        
        return {
            "model": model_name,
            "median_latency_ms": float(np.median(all_latencies)),
            "p95_latency_ms": float(np.percentile(all_latencies, 95)),
            "peak_ram_mb": peak_memory,
            "stable_throughput_qps": throughput,
        }
    
    def run_evaluation(self) -> Dict:
        """Run latency evaluation."""
        print("Running Latency & Scalability Evaluation...")
        
        autvrag_results = self.evaluate_model(self.autvrag, "AUTVRAG")
        autgrag_results = self.evaluate_model(self.autgrag, "AUTGRAG")
        
        return {
            "autvrag": autvrag_results,
            "autgrag": autgrag_results,
        }

