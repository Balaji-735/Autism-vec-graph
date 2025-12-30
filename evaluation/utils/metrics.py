"""
Metric computation helpers.
"""
import numpy as np
from typing import List

def compute_accuracy(predictions: List[str], ground_truth: List[str]) -> float:
    """Compute accuracy percentage."""
    if len(predictions) != len(ground_truth):
        raise ValueError("Predictions and ground truth must have same length")
    
    correct = sum(1 for p, g in zip(predictions, ground_truth) if p == g)
    return (correct / len(predictions)) * 100 if len(predictions) > 0 else 0.0

def compute_mrr_at_k(retrieved: List[str], relevant: List[str], k: int = 5) -> float:
    """Compute Mean Reciprocal Rank at k."""
    for rank, item in enumerate(retrieved[:k], 1):
        if item in relevant:
            return 1.0 / rank
    return 0.0

def compute_recall_at_k(retrieved: List[str], relevant: List[str], k: int = 10) -> float:
    """Compute Recall at k."""
    retrieved_set = set(retrieved[:k])
    relevant_set = set(relevant)
    if not relevant_set:
        return 0.0
    intersection = retrieved_set & relevant_set
    return len(intersection) / len(relevant_set)

def compute_precision_at_k(retrieved: List[str], relevant: List[str], k: int = 10) -> float:
    """Compute Precision at k."""
    retrieved_set = set(retrieved[:k])
    if not retrieved_set:
        return 0.0
    relevant_set = set(relevant)
    intersection = retrieved_set & relevant_set
    return len(intersection) / len(retrieved_set)

def compute_statistics(values: List[float]) -> dict:
    """Compute statistical measures."""
    if not values:
        return {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "min": 0.0,
            "max": 0.0,
            "p25": 0.0,
            "p75": 0.0,
            "p95": 0.0,
        }
    
    arr = np.array(values)
    return {
        "mean": float(np.mean(arr)),
        "median": float(np.median(arr)),
        "std": float(np.std(arr)),
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
        "p25": float(np.percentile(arr, 25)),
        "p75": float(np.percentile(arr, 75)),
        "p95": float(np.percentile(arr, 95)),
    }

