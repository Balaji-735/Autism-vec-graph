"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { 
  runVectorRAGBenchmark, 
  runGraphRAGBenchmark,
  type BenchmarkMetrics,
  type BenchmarkResponse 
} from "@/lib/optimization-api"
import type { QueryMetrics } from "@/lib/api"
import { 
  TrendingUp, 
  TrendingDown, 
  Loader2, 
  Play,
  BarChart3,
  Gauge,
  Database,
  Network,
  Cpu,
  HardDrive,
  Timer
} from "lucide-react"

interface ComparisonData {
  vectorRAG?: BenchmarkMetrics
  graphRAG?: BenchmarkMetrics
  improvements?: Record<string, number>
}

interface OptimizationDashboardProps {
  currentQuestion?: string | null
  avgVectorMetrics?: QueryMetrics | null
  avgGraphMetrics?: QueryMetrics | null
  totalQueries?: number
}

export function OptimizationDashboard({ 
  currentQuestion, 
  avgVectorMetrics, 
  avgGraphMetrics,
  totalQueries = 0 
}: OptimizationDashboardProps) {
  const [loading, setLoading] = useState<string | null>(null)
  const [comparisonData, setComparisonData] = useState<ComparisonData>({})
  
  // Use average metrics if available, otherwise use comparison data
  const vectorMetrics = avgVectorMetrics || comparisonData.vectorRAG
  const graphMetrics = avgGraphMetrics || comparisonData.graphRAG

  const runBenchmark = async (type: 'vector' | 'graph') => {
    setLoading(type)
    try {
      const question = currentQuestion || "What is autism?"
      const request = { question }
      
      let result: BenchmarkResponse
      
      if (type === 'vector') {
        result = await runVectorRAGBenchmark(request)
        setComparisonData(prev => ({ ...prev, vectorRAG: result.metrics }))
      } else {
        result = await runGraphRAGBenchmark(request)
        setComparisonData(prev => ({
          ...prev,
          graphRAG: result.metrics,
          improvements: result.improvements
        }))
      }
    } catch (error) {
      console.error(`Error running ${type} RAG benchmark:`, error)
      alert(`Failed to run ${type} RAG benchmark: ${error instanceof Error ? error.message : 'Unknown error'}`)
    } finally {
      setLoading(null)
    }
  }

  const MetricCard = ({ 
    title, 
    value, 
    unit, 
    improvement, 
    lowerIsBetter = true 
  }: { 
    title: string
    value: number | null | undefined
    unit: string
    improvement?: number
    lowerIsBetter?: boolean
  }) => {
    if (value === null || value === undefined) return null
    
    const isPositive = lowerIsBetter 
      ? (improvement && improvement > 0) 
      : (improvement && improvement > 0)
    
    return (
      <div className="p-3 rounded-lg border bg-card">
        <div className="flex items-center justify-between mb-1">
          <span className="text-xs text-muted-foreground">{title}</span>
          {improvement !== undefined && (
            <span className={`text-xs font-medium flex items-center gap-1 ${
              isPositive ? 'text-green-600' : 'text-red-600'
            }`}>
              {isPositive ? <TrendingDown className="h-3 w-3" /> : <TrendingUp className="h-3 w-3" />}
              {Math.abs(improvement).toFixed(1)}%
            </span>
          )}
        </div>
        <div className="text-lg font-bold">
          {typeof value === 'number' ? value.toFixed(2) : 'N/A'} {unit}
        </div>
      </div>
    )
  }

  const ComparisonTable = ({ 
    metrics, 
    improvements 
  }: { 
    metrics?: QueryMetrics | BenchmarkMetrics
    improvements?: Record<string, number>
  }) => {
    if (!metrics || !vectorMetrics) return null

    const getImprovement = (key: string) => improvements?.[key] || 0
    const calcImprovement = (key: keyof QueryMetrics) => {
      const vectorVal = vectorMetrics?.[key] as number | undefined
      const graphVal = metrics?.[key] as number | undefined
      if (!vectorVal || !graphVal || vectorVal === 0) return undefined
      return ((vectorVal - graphVal) / vectorVal) * 100
    }

    return (
      <div className="space-y-2">
        <h4 className="text-sm font-semibold mb-3">Graph RAG vs Vector RAG</h4>
        <div className="grid grid-cols-2 gap-2">
          <MetricCard
            title="Response Time"
            value={metrics.response_time}
            unit="s"
            improvement={calcImprovement('response_time')}
            lowerIsBetter={true}
          />
          <MetricCard
            title="Memory Usage"
            value={metrics.memory_usage_mb}
            unit="MB"
            improvement={calcImprovement('memory_usage_mb')}
            lowerIsBetter={true}
          />
          <MetricCard
            title="CPU Usage"
            value={metrics.cpu_usage_percent}
            unit="%"
            improvement={calcImprovement('cpu_usage_percent')}
            lowerIsBetter={true}
          />
          <MetricCard
            title="Throughput"
            value={metrics.tokens_per_second}
            unit="tok/s"
            improvement={calcImprovement('tokens_per_second')}
            lowerIsBetter={false}
          />
          <MetricCard
            title="Sources"
            value={metrics.sources_count}
            unit=""
            improvement={calcImprovement('sources_count')}
            lowerIsBetter={false}
          />
          <MetricCard
            title="Diversity"
            value={metrics.source_diversity}
            unit="docs"
            improvement={calcImprovement('source_diversity')}
            lowerIsBetter={false}
          />
          <MetricCard
            title="Answer Length"
            value={metrics.answer_length}
            unit="chars"
            improvement={calcImprovement('answer_length')}
            lowerIsBetter={false}
          />
          {metrics.entities_found !== undefined && (
            <MetricCard
              title="Entities Found"
              value={metrics.entities_found}
              unit=""
              improvement={undefined}
              lowerIsBetter={false}
            />
          )}
        </div>
      </div>
    )
  }

  return (
    <div className="h-full flex flex-col gap-4 overflow-y-auto">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <BarChart3 className="h-5 w-5" />
            RAG Architecture Comparison
          </CardTitle>
          <CardDescription>
            {totalQueries > 0 ? (
              <>
                Average metrics across {totalQueries} query{totalQueries !== 1 ? 'ies' : 'y'}
              </>
            ) : (
              <>
                Compare vector-based RAG vs graph-based RAG performance
                {currentQuestion && (
                  <span className="block mt-1 text-xs">
                    Benchmarking on: "{currentQuestion}"
                  </span>
                )}
              </>
            )}
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {/* Vector RAG Benchmark */}
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-sm font-semibold flex items-center gap-2">
                  <Database className="h-4 w-4 text-blue-500" />
                  Vector RAG (Baseline)
                </h3>
                <p className="text-xs text-muted-foreground">ChromaDB vector similarity search</p>
              </div>
              <Button
                size="sm"
                onClick={() => runBenchmark('vector')}
                disabled={loading !== null}
                variant="outline"
              >
                {loading === 'vector' ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <>
                    <Play className="h-4 w-4 mr-1" />
                    Run
                  </>
                )}
              </Button>
            </div>
            {vectorMetrics && (
              <div className="grid grid-cols-2 gap-2 mt-2">
                <MetricCard
                  title="Response Time"
                  value={vectorMetrics.response_time}
                  unit="s"
                />
                <MetricCard
                  title="Memory"
                  value={vectorMetrics.memory_usage_mb}
                  unit="MB"
                />
                <MetricCard
                  title="CPU"
                  value={vectorMetrics.cpu_usage_percent}
                  unit="%"
                />
                <MetricCard
                  title="Throughput"
                  value={vectorMetrics.tokens_per_second}
                  unit="tok/s"
                />
                <MetricCard
                  title="Sources"
                  value={vectorMetrics.sources_count}
                  unit=""
                />
                <MetricCard
                  title="Diversity"
                  value={vectorMetrics.source_diversity}
                  unit="docs"
                />
                <MetricCard
                  title="Answer Length"
                  value={vectorMetrics.answer_length}
                  unit="chars"
                />
              </div>
            )}
          </div>

          <div className="border-t pt-4 space-y-4">
            {/* Graph RAG */}
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-sm font-semibold flex items-center gap-2">
                    <Network className="h-4 w-4 text-purple-500" />
                    Graph RAG (Optimized)
                  </h3>
                  <p className="text-xs text-muted-foreground">Neo4j + ChromaDB hybrid retrieval</p>
                </div>
                <Button
                  size="sm"
                  onClick={() => runBenchmark('graph')}
                  disabled={loading !== null || !comparisonData.vectorRAG}
                  variant="outline"
                >
                  {loading === 'graph' ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <>
                      <Play className="h-4 w-4 mr-1" />
                      Run
                    </>
                  )}
                </Button>
              </div>
              <ComparisonTable
                metrics={graphMetrics}
                improvements={comparisonData.improvements}
              />
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

