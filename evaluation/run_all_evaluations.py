"""
Run all evaluation experiments and generate reports.
"""
import json
import os
import sys
from datetime import datetime
from typing import List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from evaluation.evaluators.qa_evaluator import QAEvaluator
from evaluation.evaluators.retrieval_evaluator import RetrievalEvaluator
from evaluation.evaluators.ablation_evaluator import AblationEvaluator
from evaluation.evaluators.latency_evaluator import LatencyEvaluator

def print_table(title: str, headers: List[str], rows: List[List[str]]):
    """Print a formatted table."""
    print(f"\n{'='*70}")
    print(f"{title:^70}")
    print(f"{'='*70}")
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            if i < len(col_widths):
                col_widths[i] = max(col_widths[i], len(str(cell)))
    
    # Print header
    header_str = " | ".join(f"{h:<{col_widths[i]}}" for i, h in enumerate(headers))
    print(header_str)
    print("-" * len(header_str))
    
    # Print rows
    for row in rows:
        row_str = " | ".join(f"{str(cell):<{col_widths[i]}}" for i, cell in enumerate(row))
        print(row_str)
    
    print("="*70)

def main():
    print("\n" + "="*70)
    print("COMPREHENSIVE EVALUATION FRAMEWORK FOR AUTISM CHATBOT")
    print("="*70)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Limit to 50 questions for faster evaluation
    MAX_QUESTIONS = 50
    print(f"Using {MAX_QUESTIONS} questions from test set for evaluation\n")
    
    results = {}
    results_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
    os.makedirs(results_dir, exist_ok=True)
    
    try:
        # 1. QA Evaluation
        print("\n" + "="*70)
        print("[1/4] MultiMedQA-Style Evaluation (Autism Q&A Benchmark)")
        print("="*70)
        qa_evaluator = QAEvaluator(max_questions=MAX_QUESTIONS)
        qa_results = qa_evaluator.run_evaluation()
        results["qa_evaluation"] = qa_results
        
        print_table(
            "QA Accuracy Results",
            ["Model", "Accuracy (%)", "Correct", "Total"],
            [
                [
                    "No RAG",
                    f"{qa_results['baseline']['accuracy']:.1f}%",
                    qa_results['baseline']['correct'],
                    qa_results['baseline']['total']
                ],
                [
                    "AUTVRAG",
                    f"{qa_results['autvrag']['accuracy']:.1f}%",
                    qa_results['autvrag']['correct'],
                    qa_results['autvrag']['total']
                ],
                [
                    "AUTGRAG",
                    f"{qa_results['autgrag']['accuracy']:.1f}%",
                    qa_results['autgrag']['correct'],
                    qa_results['autgrag']['total']
                ],
            ]
        )
        
    except Exception as e:
        print(f"Error in QA Evaluation: {e}")
        import traceback
        traceback.print_exc()
        results["qa_evaluation"] = {"error": str(e)}
    
    try:
        # 2. Retrieval Evaluation
        print("\n" + "="*70)
        print("[2/4] Retrieval Effectiveness Metrics (MRR@5, Recall@10, Latency)")
        print("="*70)
        retrieval_evaluator = RetrievalEvaluator()
        retrieval_results = retrieval_evaluator.run_evaluation()
        results["retrieval_evaluation"] = retrieval_results
        
        print_table(
            "Retrieval Metrics",
            ["Metric", "AUTVRAG", "AUTGRAG"],
            [
                [
                    "MRR@5",
                    f"{retrieval_results['autvrag']['mrr_at_5']:.3f}",
                    f"{retrieval_results['autgrag']['mrr_at_5']:.3f}"
                ],
                [
                    "Recall@10",
                    f"{retrieval_results['autvrag']['recall_at_10']:.3f}",
                    f"{retrieval_results['autgrag']['recall_at_10']:.3f}"
                ],
                [
                    "Median Latency (ms)",
                    f"{retrieval_results['autvrag']['median_latency_ms']:.1f}",
                    f"{retrieval_results['autgrag']['median_latency_ms']:.1f}"
                ],
                [
                    "p95 Latency (ms)",
                    f"{retrieval_results['autvrag']['p95_latency_ms']:.1f}",
                    f"{retrieval_results['autgrag']['p95_latency_ms']:.1f}"
                ],
            ]
        )
        
    except Exception as e:
        print(f"Error in Retrieval Evaluation: {e}")
        import traceback
        traceback.print_exc()
        results["retrieval_evaluation"] = {"error": str(e)}
    
    try:
        # 3. Ablation Study
        print("\n" + "="*70)
        print("[3/4] Ablation Study")
        print("="*70)
        ablation_evaluator = AblationEvaluator(max_questions=MAX_QUESTIONS)
        ablation_results = ablation_evaluator.run_evaluation()
        results["ablation_study"] = ablation_results
        
        print_table(
            "Ablation Study Results",
            ["Configuration", "Accuracy (%)"],
            [
                [config["name"], f"{config['accuracy']:.1f}%"]
                for config in ablation_results["configurations"]
            ]
        )
        
    except Exception as e:
        print(f"Error in Ablation Study: {e}")
        import traceback
        traceback.print_exc()
        results["ablation_study"] = {"error": str(e)}
    
    try:
        # 4. Latency & Scalability
        print("\n" + "="*70)
        print("[4/4] Response Latency & Scalability")
        print("="*70)
        latency_evaluator = LatencyEvaluator()
        latency_results = latency_evaluator.run_evaluation()
        results["latency_evaluation"] = latency_results
        
        print_table(
            "Latency & Scalability Metrics",
            ["Metric", "AUTVRAG", "AUTGRAG"],
            [
                [
                    "Median Latency (ms)",
                    f"{latency_results['autvrag']['median_latency_ms']:.1f}",
                    f"{latency_results['autgrag']['median_latency_ms']:.1f}"
                ],
                [
                    "p95 Latency (ms)",
                    f"{latency_results['autvrag']['p95_latency_ms']:.1f}",
                    f"{latency_results['autgrag']['p95_latency_ms']:.1f}"
                ],
                [
                    "Peak RAM (MB)",
                    f"{latency_results['autvrag']['peak_ram_mb']:.1f}",
                    f"{latency_results['autgrag']['peak_ram_mb']:.1f}"
                ],
                [
                    "Throughput (q/s)",
                    f"{latency_results['autvrag']['stable_throughput_qps']:.2f}",
                    f"{latency_results['autgrag']['stable_throughput_qps']:.2f}"
                ],
            ]
        )
        
    except Exception as e:
        print(f"Error in Latency Evaluation: {e}")
        import traceback
        traceback.print_exc()
        results["latency_evaluation"] = {"error": str(e)}
    
    # Save results
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = os.path.join(results_dir, f"evaluation_results_{timestamp}.json")
    
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print("\n" + "="*70)
    print("EVALUATION COMPLETE")
    print("="*70)
    print(f"Results saved to: {output_file}")
    print("="*70 + "\n")
    
    return results

if __name__ == "__main__":
    main()

