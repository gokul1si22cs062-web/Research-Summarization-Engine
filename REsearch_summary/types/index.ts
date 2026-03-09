export type AgentState = 'idle' | 'extracting' | 'analyzing' | 'processing' | 'complete' | 'error'

export interface ResearchSummary {
  abstract: string
  methods: string
  results: string
  keypoints: string[]
}

export interface ProcessingMetrics {
  originalLength: number
  summaryLength: number
  compressionRatio: number
  extractionTime: number
  analysisTime: number
  summarizationTime: number
  totalProcessingTime: number
  keywordsExtracted: number
  keywordCoverage: number
}

export interface InteractionLog {
  id: string
  type: 'info' | 'success' | 'error' | 'progress'
  message: string
  details?: string
  timestamp: Date
}

export interface DocumentStore {
  id: string
  name: string
  content: string
  uploadedAt: Date
}
