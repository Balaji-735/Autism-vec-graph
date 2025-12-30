# Evaluation Framework for Autism Chatbot

This evaluation framework implements comprehensive evaluation experiments for the Autism Chatbot RAG system, following the MultiMedQA/MedGraphRAG evaluation methodology.

## Overview

The framework evaluates four key aspects:

1. **MultiMedQA-Style Evaluation**: Measures accuracy on 100 autism-related multiple-choice questions
2. **Retrieval Effectiveness**: Evaluates MRR@5, Recall@10, and retrieval latency
3. **Ablation Study**: Compares incremental configurations (LLM only → Vector RAG → Graph RAG)
4. **Latency & Scalability**: Measures end-to-end response time, memory usage, and throughput

## Directory Structure

```
evaluation/
├── data/
│   ├── autism_qa_test_set.json      # 100 MCQ questions
│   └── retrieval_ground_truth.json  # 30 queries with relevant docs
├── evaluators/
│   ├── qa_evaluator.py              # QA accuracy evaluation
│   ├── retrieval_evaluator.py       # Retrieval metrics evaluation
│   ├── ablation_evaluator.py        # Ablation study
│   └── latency_evaluator.py         # Latency & scalability
├── models/
│   ├── baseline_llm.py              # LLM without RAG
│   ├── autvrag.py                   # Vector RAG only
│   └── autgrag.py                   # Graph-enhanced RAG
├── utils/
│   └── metrics.py                    # Metric computation helpers
├── results/                          # Evaluation results (generated)
├── run_all_evaluations.py            # Main runner script
└── README.md                         # This file
```

## Setup

1. Ensure all dependencies are installed:
   ```bash
   pip install -r requirements.txt
   ```

2. Make sure your ChromaDB and Neo4j databases are populated and accessible.

3. Verify the test datasets exist:
   - `evaluation/data/autism_qa_test_set.json` (100 questions)
   - `evaluation/data/retrieval_ground_truth.json` (30 queries)

## Running Evaluations

### Run All Evaluations

```bash
python evaluation/run_all_evaluations.py
```

This will run all four evaluation experiments sequentially and save results to `evaluation/results/`.

### Run Individual Evaluations

You can also run individual evaluators:

```python
from evaluation.evaluators.qa_evaluator import QAEvaluator

evaluator = QAEvaluator()
results = evaluator.run_evaluation()
print(results)
```

## Evaluation Components

### 1. QA Evaluation (MultiMedQA-Style)

- **Test Set**: 100 multiple-choice questions covering:
  - Diagnosis and screening
  - Symptoms and characteristics
  - Treatments and interventions
  - Comorbidities
  - Research findings
- **Models Evaluated**:
  - Baseline LLM (no RAG)
  - AUTVRAG (vector RAG only)
  - AUTGRAG (graph-enhanced RAG)
- **Metric**: Accuracy (%)

### 2. Retrieval Effectiveness

- **Test Set**: 30 representative queries
- **Metrics**:
  - **MRR@5**: Mean Reciprocal Rank at top 5
  - **Recall@10**: Recall at top 10 retrieved documents
  - **Latency**: Median and p95 retrieval latency (ms)
- **Models**: AUTVRAG vs AUTGRAG

### 3. Ablation Study

- **Configurations**:
  1. LLM only (no retrieval)
  2. LLM + Vector RAG (AUTVRAG)
  3. LLM + Full AUTGRAG
- **Metric**: Accuracy on the same 100-question test set

### 4. Latency & Scalability

- **Metrics**:
  - Median and p95 end-to-end latency (ms)
  - Peak RAM usage (MB)
  - Stable throughput (queries/second)
- **Test**: 20 representative queries, load testing with parallel requests

## Results Format

Results are saved as JSON files in `evaluation/results/` with the following structure:

```json
{
  "qa_evaluation": {
    "baseline": {"accuracy": 45.0, "correct": 45, "total": 100, ...},
    "autvrag": {"accuracy": 62.0, "correct": 62, "total": 100, ...},
    "autgrag": {"accuracy": 75.0, "correct": 75, "total": 100, ...}
  },
  "retrieval_evaluation": {
    "autvrag": {"mrr_at_5": 0.65, "recall_at_10": 0.80, ...},
    "autgrag": {"mrr_at_5": 0.72, "recall_at_10": 0.85, ...}
  },
  "ablation_study": {...},
  "latency_evaluation": {...}
}
```

## Notes

- The evaluation framework assumes:
  - ChromaDB is populated and accessible at `chroma/`
  - Neo4j is running and configured (for AUTGRAG)
  - Ollama is running with the specified model (default: "mistral")
- Evaluation can take significant time (30-60 minutes for full evaluation)
- Individual evaluations can be run separately for faster iteration

## Troubleshooting

1. **Import Errors**: Make sure you're running from the project root directory
2. **Database Errors**: Verify ChromaDB and Neo4j are accessible
3. **Model Errors**: Ensure Ollama is running and the model is available
4. **Memory Issues**: Reduce the number of test queries or parallel workers in latency evaluation

