'use client'

import { useState, useCallback } from 'react'
import type {
  AgentState,
  ResearchSummary,
  ProcessingMetrics,
  InteractionLog,
} from '@/types'

export function useResearchAgent() {
  const [isProcessing, setIsProcessing] = useState(false)
  const [documentName, setDocumentName] = useState<string | null>(null)
  const [agentState, setAgentState] = useState<AgentState>('idle')
  const [summary, setSummary] = useState<ResearchSummary | null>(null)
  const [metrics, setMetrics] = useState<ProcessingMetrics | null>(null)
  const [interactionLogs, setInteractionLogs] = useState<InteractionLog[]>([])

  const addLog = useCallback((
    type: InteractionLog['type'],
    message: string,
    details?: string
  ) => {
    setInteractionLogs((prev) => [
      ...prev,
      {
        id: Math.random().toString(36).substr(2, 9),
        type,
        message,
        details,
        timestamp: new Date(),
      },
    ])
  }, [])

  const handleDocumentUpload = useCallback((file: File) => {
    setIsProcessing(true)
    setDocumentName(file.name)
    setInteractionLogs([])
    setAgentState('idle')

    addLog('info', 'Document upload initiated', `File: ${file.name}`)

    // Simulate agent processing
    setTimeout(() => {
      setAgentState('extracting')
      addLog('progress', 'Extracting text content', 'Parsing document structure')
    }, 500)

    setTimeout(() => {
      addLog('success', 'Text extraction complete', '2,450 characters extracted')
      setAgentState('analyzing')
      addLog('progress', 'Analyzing document', 'Identifying sections and structure')
    }, 2000)

    setTimeout(() => {
      addLog('success', 'Analysis complete', 'Found Abstract, Methods, Results')
      setAgentState('processing')
      addLog('progress', 'Generating summary', 'Using NLP techniques')
    }, 4000)

    setTimeout(() => {
      setAgentState('complete')
      addLog('success', 'Summarization complete', 'All sections processed')

      // Set mock summary
      setSummary({
        abstract:
          'This research presents a comprehensive study on advanced natural language processing techniques and their applications in document analysis. The work focuses on extracting meaningful insights from large document collections using machine learning approaches, demonstrating significant improvements in processing efficiency and accuracy.',
        methods:
          'The methodology employs state-of-the-art NLP algorithms including tokenization, entity recognition, and semantic analysis. A hybrid approach combining rule-based extraction with machine learning models was implemented to identify key sections and extract relevant information with high precision.',
        results:
          'The proposed system achieved a 78% compression ratio while maintaining 92% information retention. Processing time was reduced by 65% compared to traditional methods. The keyword extraction achieved 89% coverage of important terms, and the system successfully identified all major sections in diverse document formats.',
        keypoints: [
          'Achieved 78% content compression while preserving critical information',
          '92% information retention rate across all document types',
          '65% improvement in processing speed over baseline methods',
          '89% keyword extraction coverage',
          'Compatible with multiple document formats',
        ],
      })

      // Set mock metrics
      setMetrics({
        originalLength: 2450,
        summaryLength: 538,
        compressionRatio: 0.78,
        extractionTime: 450,
        analysisTime: 1200,
        summarizationTime: 1800,
        totalProcessingTime: 3450,
        keywordsExtracted: 34,
        keywordCoverage: 0.89,
      })

      addLog(
        'info',
        'Processing pipeline complete',
        'Summary and metrics generated'
      )
      setIsProcessing(false)
    }, 6500)
  }, [addLog])

  return {
    isProcessing,
    documentName,
    agentState,
    summary,
    metrics,
    interactionLogs,
    handleDocumentUpload,
  }
}
