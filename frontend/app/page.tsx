"use client"

import { useState, useRef, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Textarea } from "@/components/ui/textarea"
import { ScrollArea } from "@/components/ui/scroll-area"
import { queryRAG, queryGraphRAG, type QueryResponse, type QueryMetrics, type Source, getPdfUrl } from "@/lib/api"
import { Send, Loader2, Bot, User, FileText, ExternalLink, Database, Network, BarChart3, ChevronLeft, ChevronRight } from "lucide-react"
import { HealthIndicator } from "@/components/health-indicator"
import { OptimizationDashboard } from "@/components/optimization-dashboard"

interface Message {
  id: string
  role: "user" | "assistant"
  content: string
  sources?: Source[]
  metrics?: QueryMetrics
  timestamp: Date
  ragType?: "vector" | "graph"
}

type ActiveView = "comparison" | "dashboard"

export default function Home() {
  const [input, setInput] = useState("")
  const [vectorMessages, setVectorMessages] = useState<Message[]>([])
  const [graphMessages, setGraphMessages] = useState<Message[]>([])
  const [isLoadingVector, setIsLoadingVector] = useState(false)
  const [isLoadingGraph, setIsLoadingGraph] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [activeView, setActiveView] = useState<ActiveView>("comparison")
  const [showGraphRAG, setShowGraphRAG] = useState(true) // Toggle for Graph RAG visibility
  const [allMetrics, setAllMetrics] = useState<{ vector: QueryMetrics[], graph: QueryMetrics[] }>({ vector: [], graph: [] })
  const vectorEndRef = useRef<HTMLDivElement>(null)
  const graphEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = (ref: React.RefObject<HTMLDivElement>) => {
    ref.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom(vectorEndRef)
  }, [vectorMessages])

  useEffect(() => {
    scrollToBottom(graphEndRef)
  }, [graphMessages])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim() || isLoadingVector || isLoadingGraph) return

    const question = input.trim()
    setInput("")
    setError(null)

    const userMessage: Message = {
      id: Date.now().toString(),
      role: "user",
      content: question,
      timestamp: new Date(),
    }

    // Add user message to both sides
    setVectorMessages((prev) => [...prev, userMessage])
    setGraphMessages((prev) => [...prev, { ...userMessage, id: (Date.now() + 1).toString() }])

    // Run both queries in parallel
    setIsLoadingVector(true)
    setIsLoadingGraph(true)

    // Track client-side timing for total latency
    const vectorStartTime = performance.now()
    const graphStartTime = performance.now()

    const vectorPromise = queryRAG(question).then((response: QueryResponse) => {
      const vectorTotalTime = (performance.now() - vectorStartTime) / 1000 // Convert to seconds
      console.log("Vector RAG Response:", response) // Debug log
      console.log(`Vector RAG - Server time: ${response.metrics?.response_time?.toFixed(2)}s, Total time: ${vectorTotalTime.toFixed(2)}s`)
      const assistantMessage: Message = {
        id: (Date.now() + 2).toString(),
        role: "assistant",
        content: response.answer,
        sources: response.sources,
        metrics: {
          ...response.metrics,
          total_time: vectorTotalTime, // Add client-side total time
        },
        timestamp: new Date(),
        ragType: "vector",
      }
      console.log("Vector Message with metrics:", assistantMessage.metrics) // Debug log
      setVectorMessages((prev) => [...prev, assistantMessage])
      if (response.metrics) {
        setAllMetrics((prev) => ({
          ...prev,
          vector: [...prev.vector, { ...response.metrics!, total_time: vectorTotalTime }],
        }))
      }
      setIsLoadingVector(false)
    }).catch((err) => {
      const errorMessage = err instanceof Error ? err.message : "An error occurred"
      setError(`Vector RAG error: ${errorMessage}`)
      console.error("Vector RAG Error:", err) // Debug log
      setIsLoadingVector(false)
    })

    const graphPromise = queryGraphRAG(question).then((response: QueryResponse) => {
      const graphTotalTime = (performance.now() - graphStartTime) / 1000 // Convert to seconds
      console.log("Graph RAG Response:", response) // Debug log
      console.log(`Graph RAG - Server time: ${response.metrics?.response_time?.toFixed(2)}s, Total time: ${graphTotalTime.toFixed(2)}s`)
      const assistantMessage: Message = {
        id: (Date.now() + 3).toString(),
        role: "assistant",
        content: response.answer,
        sources: response.sources,
        metrics: {
          ...response.metrics,
          total_time: graphTotalTime, // Add client-side total time
        },
        timestamp: new Date(),
        ragType: "graph",
      }
      console.log("Graph Message with metrics:", assistantMessage.metrics) // Debug log
      setGraphMessages((prev) => [...prev, assistantMessage])
      if (response.metrics) {
        setAllMetrics((prev) => ({
          ...prev,
          graph: [...prev.graph, { ...response.metrics!, total_time: graphTotalTime }],
        }))
      }
      setIsLoadingGraph(false)
    }).catch((err) => {
      const errorMessage = err instanceof Error ? err.message : "An error occurred"
      setError(`Graph RAG error: ${errorMessage}`)
      console.error("Graph RAG Error:", err) // Debug log
      setIsLoadingGraph(false)
    })

    await Promise.allSettled([vectorPromise, graphPromise])
  }

  const renderMessage = (message: Message, ragType: "vector" | "graph") => (
    <div
      key={message.id}
      className={`flex gap-4 ${
        message.role === "user" ? "justify-end" : "justify-start"
      }`}
    >
      {message.role === "assistant" && (
        <div className="flex-shrink-0">
          <div className="h-10 w-10 rounded-full bg-primary/10 flex items-center justify-center">
            {ragType === "vector" ? (
              <Database className="h-5 w-5 text-blue-500" />
            ) : (
              <Network className="h-5 w-5 text-purple-500" />
            )}
          </div>
        </div>
      )}

      <div
        className={`flex flex-col gap-2 max-w-[85%] ${
          message.role === "user" ? "items-end" : "items-start"
        }`}
      >
        <div
          className={`rounded-lg px-4 py-3 ${
            message.role === "user"
              ? "bg-primary text-primary-foreground"
              : "bg-muted"
          }`}
        >
          <p className="whitespace-pre-wrap break-words">{message.content}</p>
        </div>

        {message.sources && message.sources.length > 0 && (
          <div className="w-full space-y-2 mt-2">
            <p className="text-xs text-muted-foreground font-medium flex items-center gap-1">
              <FileText className="h-3 w-3" />
              Sources ({message.sources.length})
            </p>
            <div className="space-y-1">
              {message.sources.slice(0, 3).map((source, idx) => {
                const pdfUrl = source.pdf_url ? getPdfUrl(source.pdf_url) : null
                const displayName = source.filename || `Source ${idx + 1}`

                return (
                  <div key={idx} className="text-xs p-2 rounded border bg-card/50 border-border">
                    {pdfUrl ? (
                      <a
                        href={pdfUrl}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="font-medium text-primary hover:underline inline-flex items-center gap-1"
                      >
                        {displayName}
                        <ExternalLink className="h-3 w-3" />
                      </a>
                    ) : (
                      <p className="font-medium">{displayName}</p>
                    )}
                    <p className="text-muted-foreground line-clamp-2 mt-1">
                      {source.content}
                    </p>
                  </div>
                )
              })}
            </div>
          </div>
        )}

        {message.metrics ? (
          <div className="w-full mt-3 p-3 rounded-lg border-2 bg-card border-border shadow-sm">
            <p className="font-semibold mb-2 text-sm flex items-center gap-2 text-primary">
              <BarChart3 className="h-4 w-4" />
              Performance Metrics
            </p>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div className="flex justify-between items-center p-1.5 rounded bg-muted/50">
                <span className="text-muted-foreground">Server Time:</span>
                <span className="font-medium">{(message.metrics.response_time || 0).toFixed(2)}s</span>
              </div>
              {message.metrics.total_time !== undefined && (
                <div className="flex justify-between items-center p-1.5 rounded bg-blue-50 dark:bg-blue-950/20">
                  <span className="text-muted-foreground">Total Time:</span>
                  <span className="font-medium text-blue-600 dark:text-blue-400">{(message.metrics.total_time || 0).toFixed(2)}s</span>
                </div>
              )}
              <div className="flex justify-between items-center p-1.5 rounded bg-muted/50">
                <span className="text-muted-foreground">Sources:</span>
                <span className="font-medium">{message.metrics.sources_count || 0}</span>
              </div>
              <div className="flex justify-between items-center p-1.5 rounded bg-muted/50">
                <span className="text-muted-foreground">Diversity:</span>
                <span className="font-medium">{message.metrics.source_diversity || 0} docs</span>
              </div>
              <div className="flex justify-between items-center p-1.5 rounded bg-muted/50">
                <span className="text-muted-foreground">Answer Length:</span>
                <span className="font-medium">{message.metrics.answer_length || 0} chars</span>
              </div>
              {ragType === "graph" && message.metrics.entities_found !== undefined && (
                <>
                  <div className="flex justify-between items-center p-1.5 rounded bg-purple-50 dark:bg-purple-950/20">
                    <span className="text-muted-foreground">Entities Found:</span>
                    <span className="font-medium text-purple-600 dark:text-purple-400">{message.metrics.entities_found}</span>
                  </div>
                  <div className="flex justify-between items-center p-1.5 rounded bg-purple-50 dark:bg-purple-950/20">
                    <span className="text-muted-foreground">Graph Depth:</span>
                    <span className="font-medium text-purple-600 dark:text-purple-400">{message.metrics.graph_traversal_depth || 0}</span>
                  </div>
                </>
              )}
              {message.metrics.memory_usage_mb !== undefined && (
                <div className="flex justify-between items-center p-1.5 rounded bg-muted/50">
                  <span className="text-muted-foreground">Memory:</span>
                  <span className="font-medium">{(message.metrics.memory_usage_mb || 0).toFixed(1)} MB</span>
                </div>
              )}
              {message.metrics.cpu_usage_percent !== undefined && (
                <div className="flex justify-between items-center p-1.5 rounded bg-muted/50">
                  <span className="text-muted-foreground">CPU:</span>
                  <span className="font-medium">{(message.metrics.cpu_usage_percent || 0).toFixed(1)}%</span>
                </div>
              )}
            </div>
          </div>
        ) : message.role === "assistant" ? (
          <div className="w-full mt-2 p-2 rounded border-2 border-dashed border-yellow-500/50 bg-yellow-50 dark:bg-yellow-950/20 text-xs">
            <p className="font-medium text-yellow-700 dark:text-yellow-400">
              ⚠️ Metrics not available for this response
            </p>
            <p className="text-muted-foreground mt-1">
              Check browser console (F12) for debug information
            </p>
          </div>
        ) : null}

        <p className="text-xs text-muted-foreground">
          {message.timestamp.toLocaleTimeString()}
        </p>
      </div>

      {message.role === "user" && (
        <div className="flex-shrink-0">
          <div className="h-10 w-10 rounded-full bg-primary/10 flex items-center justify-center">
            <User className="h-5 w-5 text-primary" />
          </div>
        </div>
      )}
    </div>
  )

  const calculateAverageMetrics = (metrics: QueryMetrics[]): QueryMetrics | null => {
    if (metrics.length === 0) return null

    const avg = (key: keyof QueryMetrics) => {
      const values = metrics.map((m) => m[key]).filter((v) => v !== undefined) as number[]
      return values.length > 0 ? values.reduce((a, b) => a + b, 0) / values.length : undefined
    }

    return {
      response_time: avg("response_time"),
      memory_usage_mb: avg("memory_usage_mb"),
      cpu_usage_percent: avg("cpu_usage_percent"),
      tokens_per_second: avg("tokens_per_second"),
      sources_count: avg("sources_count"),
      source_diversity: avg("source_diversity"),
      average_relevance_score: avg("average_relevance_score"),
      answer_length: avg("answer_length"),
      entities_found: avg("entities_found"),
      graph_traversal_depth: avg("graph_traversal_depth"),
    }
  }

  const avgVectorMetrics = calculateAverageMetrics(allMetrics.vector)
  const avgGraphMetrics = calculateAverageMetrics(allMetrics.graph)

  return (
    <div className="min-h-screen bg-gradient-to-br from-background to-muted/20">
      <div className="container mx-auto max-w-[1800px] py-8 px-4">
        <Card className="mb-4">
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle className="flex items-center gap-2">
                  <Bot className="h-6 w-6 text-primary" />
                  RAG Architecture Comparison
                </CardTitle>
                <CardDescription>
                  Compare Vector RAG vs Graph RAG side-by-side
                </CardDescription>
              </div>
              <div className="flex items-center gap-2">
                <div className="flex gap-1 border rounded-lg p-1">
                  <Button
                    variant={activeView === "comparison" ? "default" : "ghost"}
                    size="sm"
                    onClick={() => setActiveView("comparison")}
                    className="h-8"
                  >
                    Compare
                  </Button>
                  <Button
                    variant={activeView === "dashboard" ? "default" : "ghost"}
                    size="sm"
                    onClick={() => setActiveView("dashboard")}
                    className="h-8"
                  >
                    <BarChart3 className="h-4 w-4 mr-1" />
                    Dashboard
                  </Button>
                </div>
                <HealthIndicator />
              </div>
            </div>
          </CardHeader>
        </Card>

        {activeView === "dashboard" ? (
          <OptimizationDashboard
            avgVectorMetrics={avgVectorMetrics}
            avgGraphMetrics={avgGraphMetrics}
            totalQueries={allMetrics.vector.length}
          />
        ) : (
          <>
            <Card className="mb-4">
              <CardContent className="p-4">
                <form onSubmit={handleSubmit} className="flex gap-2">
                  <Textarea
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    placeholder="Ask a question to compare both RAG systems..."
                    className="min-h-[60px] max-h-[120px] resize-none"
                    onKeyDown={(e) => {
                      if (e.key === "Enter" && !e.shiftKey) {
                        e.preventDefault()
                        handleSubmit(e)
                      }
                    }}
                    disabled={isLoadingVector || isLoadingGraph}
                  />
                  <Button
                    type="submit"
                    disabled={isLoadingVector || isLoadingGraph || !input.trim()}
                    className="self-end"
                    size="icon"
                  >
                    {(isLoadingVector || isLoadingGraph) ? (
                      <Loader2 className="h-4 w-4 animate-spin" />
                    ) : (
                      <Send className="h-4 w-4" />
                    )}
                  </Button>
                </form>
                {error && (
                  <div className="mt-2 text-sm text-destructive bg-destructive/10 p-2 rounded">
                    {error}
                  </div>
                )}
              </CardContent>
            </Card>

            <div className={`grid gap-4 h-[calc(100vh-16rem)] ${showGraphRAG ? 'grid-cols-1 lg:grid-cols-2' : 'grid-cols-1'}`}>
              {/* Vector RAG Side */}
              <Card className="h-full flex flex-col relative">
                {/* Toggle Button */}
                <Button
                  variant="outline"
                  size="icon"
                  className="absolute -right-3 top-1/2 -translate-y-1/2 z-10 h-8 w-8 rounded-full shadow-lg bg-background border-2 hover:bg-primary hover:text-primary-foreground transition-all"
                  onClick={() => setShowGraphRAG(!showGraphRAG)}
                  title={showGraphRAG ? "Hide Graph RAG" : "Show Graph RAG"}
                >
                  {showGraphRAG ? (
                    <ChevronRight className="h-4 w-4" />
                  ) : (
                    <ChevronLeft className="h-4 w-4" />
                  )}
                </Button>
                <CardHeader className="border-b">
                  <CardTitle className="flex items-center gap-2">
                    <Database className="h-5 w-5 text-blue-500" />
                    Vector RAG
                  </CardTitle>
                  <CardDescription>ChromaDB similarity search</CardDescription>
                </CardHeader>
                <CardContent className="flex-1 flex flex-col p-0 overflow-hidden min-h-0">
                  <ScrollArea className="flex-1 p-6 min-h-0">
                    {vectorMessages.length === 0 ? (
                      <div className="flex flex-col items-center justify-center h-full text-center text-muted-foreground">
                        <Database className="h-12 w-12 opacity-50 mb-4" />
                        <p>Vector RAG responses will appear here</p>
                      </div>
                    ) : (
                      <div className="space-y-6">
                        {vectorMessages.map((message) => renderMessage(message, "vector"))}
                        {isLoadingVector && (
                          <div className="flex gap-4 justify-start">
                            <div className="flex-shrink-0">
                              <div className="h-10 w-10 rounded-full bg-primary/10 flex items-center justify-center">
                                <Loader2 className="h-5 w-5 animate-spin text-primary" />
                              </div>
                            </div>
                            <div className="bg-muted rounded-lg px-4 py-3">
                              <p className="text-sm">Processing...</p>
                            </div>
                          </div>
                        )}
                        <div ref={vectorEndRef} />
                      </div>
                    )}
                  </ScrollArea>
                </CardContent>
              </Card>

              {/* Graph RAG Side */}
              {showGraphRAG && (
              <Card className="h-full flex flex-col">
                <CardHeader className="border-b">
                  <CardTitle className="flex items-center gap-2">
                    <Network className="h-5 w-5 text-purple-500" />
                    Graph RAG
                  </CardTitle>
                  <CardDescription>Neo4j + ChromaDB hybrid</CardDescription>
                </CardHeader>
                <CardContent className="flex-1 flex flex-col p-0 overflow-hidden min-h-0">
                  <ScrollArea className="flex-1 p-6 min-h-0">
                    {graphMessages.length === 0 ? (
                      <div className="flex flex-col items-center justify-center h-full text-center text-muted-foreground">
                        <Network className="h-12 w-12 opacity-50 mb-4" />
                        <p>Graph RAG responses will appear here</p>
                      </div>
                    ) : (
                      <div className="space-y-6">
                        {graphMessages.map((message) => renderMessage(message, "graph"))}
                        {isLoadingGraph && (
                          <div className="flex gap-4 justify-start">
                            <div className="flex-shrink-0">
                              <div className="h-10 w-10 rounded-full bg-primary/10 flex items-center justify-center">
                                <Loader2 className="h-5 w-5 animate-spin text-primary" />
                              </div>
                            </div>
                            <div className="bg-muted rounded-lg px-4 py-3">
                              <p className="text-sm">Processing...</p>
                            </div>
                          </div>
                        )}
                        <div ref={graphEndRef} />
                      </div>
                    )}
                  </ScrollArea>
                </CardContent>
              </Card>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  )
}
