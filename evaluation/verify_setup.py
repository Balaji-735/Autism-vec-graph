"""
Quick verification script to test evaluation framework setup.
"""
import os
import sys
import json

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def check_file(filepath, description):
    """Check if a file exists."""
    if os.path.exists(filepath):
        print(f"[OK] {description}: {filepath}")
        return True
    else:
        print(f"[FAIL] {description}: {filepath} (NOT FOUND)")
        return False

def check_test_set():
    """Verify test set file structure."""
    test_set_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "data",
        "autism_qa_test_set.json"
    )
    
    if not os.path.exists(test_set_path):
        print(f"[FAIL] Test set not found: {test_set_path}")
        return False
    
    try:
        with open(test_set_path, 'r') as f:
            test_set = json.load(f)
        
        if not isinstance(test_set, list):
            print("✗ Test set is not a list")
            return False
        
        print(f"[OK] Test set loaded: {len(test_set)} questions")
        
        # Check structure of first question
        if len(test_set) > 0:
            first_q = test_set[0]
            required_fields = ['id', 'question', 'options', 'correct_answer']
            for field in required_fields:
                if field not in first_q:
                    print(f"[FAIL] Missing required field: {field}")
                    return False
            
            if not isinstance(first_q['options'], dict) or len(first_q['options']) != 4:
                print("[FAIL] Options should be a dict with 4 keys (A, B, C, D)")
                return False
        
        print("[OK] Test set structure is valid")
        return True
        
    except json.JSONDecodeError as e:
        print(f"[FAIL] Invalid JSON: {e}")
        return False
    except Exception as e:
        print(f"[FAIL] Error loading test set: {e}")
        return False

def check_retrieval_ground_truth():
    """Verify retrieval ground truth file."""
    gt_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "data",
        "retrieval_ground_truth.json"
    )
    
    if not os.path.exists(gt_path):
        print(f"[FAIL] Retrieval ground truth not found: {gt_path}")
        return False
    
    try:
        with open(gt_path, 'r') as f:
            gt = json.load(f)
        
        if not isinstance(gt, list):
            print("[FAIL] Ground truth is not a list")
            return False
        
        print(f"[OK] Retrieval ground truth loaded: {len(gt)} queries")
        return True
        
    except Exception as e:
        print(f"[FAIL] Error loading ground truth: {e}")
        return False

def check_imports():
    """Check if all required modules can be imported."""
    print("\nChecking imports...")
    
    try:
        from evaluation.models.baseline_llm import BaselineLLM
        print("[OK] baseline_llm")
    except Exception as e:
        print(f"[FAIL] baseline_llm: {e}")
        return False
    
    try:
        from evaluation.models.autvrag import AUTVRAG
        print("[OK] autvrag")
    except Exception as e:
        print(f"[FAIL] autvrag: {e}")
        return False
    
    try:
        from evaluation.models.autgrag import AUTGRAG
        print("[OK] autgrag")
    except Exception as e:
        print(f"[FAIL] autgrag: {e}")
        return False
    
    try:
        from evaluation.evaluators.qa_evaluator import QAEvaluator
        print("[OK] qa_evaluator")
    except Exception as e:
        print(f"[FAIL] qa_evaluator: {e}")
        return False
    
    try:
        from evaluation.evaluators.retrieval_evaluator import RetrievalEvaluator
        print("[OK] retrieval_evaluator")
    except Exception as e:
        print(f"[FAIL] retrieval_evaluator: {e}")
        return False
    
    try:
        from evaluation.evaluators.ablation_evaluator import AblationEvaluator
        print("[OK] ablation_evaluator")
    except Exception as e:
        print(f"[FAIL] ablation_evaluator: {e}")
        return False
    
    try:
        from evaluation.evaluators.latency_evaluator import LatencyEvaluator
        print("[OK] latency_evaluator")
    except Exception as e:
        print(f"[FAIL] latency_evaluator: {e}")
        return False
    
    return True

def check_directories():
    """Check if required directories exist."""
    print("\nChecking directories...")
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dirs = [
        ("data", os.path.join(base_dir, "data")),
        ("results", os.path.join(base_dir, "results")),
        ("models", os.path.join(base_dir, "models")),
        ("evaluators", os.path.join(base_dir, "evaluators")),
        ("utils", os.path.join(base_dir, "utils")),
    ]
    
    all_exist = True
    for name, path in dirs:
        if os.path.exists(path):
            print(f"[OK] {name}/")
        else:
            print(f"[FAIL] {name}/ (NOT FOUND)")
            all_exist = False
    
    return all_exist

def main():
    print("="*70)
    print("EVALUATION FRAMEWORK SETUP VERIFICATION")
    print("="*70)
    
    all_ok = True
    
    # Check directories
    if not check_directories():
        all_ok = False
    
    # Check test set
    print("\nChecking test datasets...")
    if not check_test_set():
        all_ok = False
    
    if not check_retrieval_ground_truth():
        all_ok = False
    
    # Check imports
    if not check_imports():
        all_ok = False
    
    print("\n" + "="*70)
    if all_ok:
        print("[SUCCESS] ALL CHECKS PASSED - Ready to run evaluations!")
        print("\nRun: python evaluation/run_all_evaluations.py")
    else:
        print("[ERROR] SOME CHECKS FAILED - Please fix the issues above")
    print("="*70)

if __name__ == "__main__":
    main()

