# Quick Start Guide - Evaluation Framework

## ✅ Setup Complete!

All evaluation framework components have been created and verified. You're ready to run evaluations!

## 🚀 Running Evaluations

### Option 1: Run All Evaluations (Recommended)

```bash
python evaluation/run_all_evaluations.py
```

This will run all 4 evaluation experiments:
1. **QA Evaluation** - Tests accuracy on 100 MCQ questions
2. **Retrieval Evaluation** - Measures MRR@5, Recall@10, and latency
3. **Ablation Study** - Compares incremental configurations
4. **Latency & Scalability** - Measures response time and throughput

**Expected Duration**: 30-60 minutes (depending on your system)

### Option 2: Run Individual Evaluations

```python
# QA Evaluation only
from evaluation.evaluators.qa_evaluator import QAEvaluator
evaluator = QAEvaluator()
results = evaluator.run_evaluation()
print(results)

# Retrieval Evaluation only
from evaluation.evaluators.retrieval_evaluator import RetrievalEvaluator
evaluator = RetrievalEvaluator()
results = evaluator.run_evaluation()
print(results)
```

## 📊 What Gets Evaluated

### 1. MultiMedQA-Style Evaluation
- **Test Set**: 100 autism-related multiple-choice questions
- **Models**: Baseline LLM, AUTVRAG, AUTGRAG
- **Output**: Accuracy percentage for each model

### 2. Retrieval Effectiveness
- **Test Set**: 30 representative queries
- **Metrics**: 
  - MRR@5 (Mean Reciprocal Rank)
  - Recall@10
  - Retrieval latency (median, p95)
- **Models**: AUTVRAG vs AUTGRAG

### 3. Ablation Study
- **Configurations**:
  1. LLM only (no retrieval)
  2. LLM + Vector RAG
  3. LLM + Full Graph RAG
- **Output**: Accuracy for each configuration

### 4. Latency & Scalability
- **Metrics**:
  - End-to-end latency (median, p95)
  - Peak RAM usage
  - Throughput (queries/second)
- **Models**: AUTVRAG vs AUTGRAG

## 📁 Results

Results are saved to `evaluation/results/evaluation_results_YYYYMMDD_HHMMSS.json`

The JSON file contains:
- Detailed results for each evaluation
- Per-question predictions
- Performance metrics
- Summary tables

## ⚙️ Prerequisites

Before running, ensure:
- ✅ ChromaDB is populated (vector database)
- ✅ Neo4j is running (for AUTGRAG evaluation)
- ✅ Ollama is running with your model (default: "mistral")
- ✅ All dependencies installed (`pip install -r requirements.txt`)

## 🔍 Verify Setup

Run the verification script to check everything is ready:

```bash
python evaluation/verify_setup.py
```

## 📝 Notes

- The evaluation can take significant time (30-60 minutes)
- Individual evaluations can be run separately for faster iteration
- Results are automatically saved to JSON files
- Progress is printed to console during execution

## 🐛 Troubleshooting

**Import Errors**: Make sure you're running from the project root directory

**Database Errors**: Verify ChromaDB and Neo4j are accessible

**Model Errors**: Ensure Ollama is running and the model is available

**Memory Issues**: Reduce test queries or parallel workers in latency evaluation

## 📚 More Information

See `evaluation/README.md` for detailed documentation.

