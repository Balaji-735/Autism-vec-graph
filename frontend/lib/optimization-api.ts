const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface BenchmarkMetrics {
  response_time: number;
  memory_usage_mb: number;
  cpu_usage_percent: number;
  tokens_per_second: number;
  model_size_mb?: number | null;
  latency_p50?: number | null;
  latency_p95?: number | null;
  latency_p99?: number | null;
}

export interface BenchmarkRequest {
  question?: string;
  test_queries?: string[];
}

export interface BenchmarkResponse {
  technique: string;
  model_name: string;
  metrics: BenchmarkMetrics;
  baseline_metrics?: BenchmarkMetrics;
  improvements?: Record<string, number>;
  answer?: string;
  sources_count?: number;
}

export async function runVectorRAGBenchmark(request?: BenchmarkRequest): Promise<BenchmarkResponse> {
  const response = await fetch(`${API_BASE_URL}/api/benchmark/vector_rag`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request || {}),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP error! status: ${response.status}`);
  }

  return response.json();
}

export async function runGraphRAGBenchmark(request?: BenchmarkRequest): Promise<BenchmarkResponse> {
  const response = await fetch(`${API_BASE_URL}/api/benchmark/graph_rag`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request || {}),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP error! status: ${response.status}`);
  }

  return response.json();
}










