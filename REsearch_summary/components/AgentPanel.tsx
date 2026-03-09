'use client'

import { Zap, State, ArrowRight, CheckCircle2 } from 'lucide-react'
import type { AgentState } from '@/types'

interface AgentPanelProps {
  agentState: AgentState
  isProcessing: boolean
}

const STATE_DESCRIPTIONS: Record<AgentState, string> = {
  idle: 'Waiting for document upload',
  extracting: 'Extracting text and key information',
  processing: 'Processing with NLP and summarization',
  analyzing: 'Analyzing document structure',
  complete: 'Summarization complete',
  error: 'An error occurred during processing',
}

const STATE_COLORS: Record<AgentState, string> = {
  idle: 'bg-muted text-muted-foreground',
  extracting: 'bg-blue-100 text-blue-700 dark:bg-blue-900 dark:text-blue-300',
  processing: 'bg-yellow-100 text-yellow-700 dark:bg-yellow-900 dark:text-yellow-300',
  analyzing: 'bg-purple-100 text-purple-700 dark:bg-purple-900 dark:text-purple-300',
  complete: 'bg-green-100 text-green-700 dark:bg-green-900 dark:text-green-300',
  error: 'bg-red-100 text-red-700 dark:bg-red-900 dark:text-red-300',
}

const AGENT_FLOW = ['idle', 'extracting', 'analyzing', 'processing', 'complete'] as const

export default function AgentPanel({ agentState, isProcessing }: AgentPanelProps) {
  const currentIndex = AGENT_FLOW.indexOf(agentState as any)

  return (
    <div className="rounded-lg border border-border bg-card p-6 space-y-6">
      {/* Agent Status Header */}
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center">
          <Zap className="w-5 h-5 text-primary" />
        </div>
        <div>
          <h2 className="font-semibold text-foreground">Agentic Processing</h2>
          <p className="text-sm text-muted-foreground">Live agent state</p>
        </div>
      </div>

      {/* State Indicator */}
      <div className="flex items-center gap-2">
        <span className="text-sm text-muted-foreground">Current State:</span>
        <span
          className={`px-3 py-1 rounded-full text-sm font-medium ${STATE_COLORS[agentState]}`}
        >
          {agentState.charAt(0).toUpperCase() + agentState.slice(1)}
        </span>
      </div>

      {/* State Description */}
      <p className="text-sm text-foreground/80">
        {STATE_DESCRIPTIONS[agentState]}
      </p>

      {/* State Flow Visualization */}
      <div className="space-y-3">
        <p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">
          Processing Pipeline
        </p>
        <div className="space-y-2">
          {AGENT_FLOW.map((state, index) => {
            const isCompleted = index < currentIndex
            const isCurrent = index === currentIndex
            const isPending = index > currentIndex

            return (
              <div key={state} className="flex items-center gap-3">
                <div
                  className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-semibold transition-all ${
                    isCompleted
                      ? 'bg-primary text-primary-foreground'
                      : isCurrent
                        ? 'bg-primary/50 text-primary animate-pulse'
                        : 'bg-border text-muted-foreground'
                  }`}
                >
                  {isCompleted ? (
                    <CheckCircle2 className="w-4 h-4" />
                  ) : (
                    <span>{index + 1}</span>
                  )}
                </div>
                <span
                  className={`text-sm font-medium ${
                    isCompleted || isCurrent
                      ? 'text-foreground'
                      : 'text-muted-foreground'
                  }`}
                >
                  {state.charAt(0).toUpperCase() + state.slice(1)}
                </span>
                {index < AGENT_FLOW.length - 1 && (
                  <ArrowRight
                    className={`w-4 h-4 ml-auto ${
                      isCompleted
                        ? 'text-primary'
                        : 'text-border'
                    }`}
                  />
                )}
              </div>
            )
          })}
        </div>
      </div>

      {/* Processing Info */}
      {isProcessing && (
        <div className="bg-primary/5 border border-primary/20 rounded-lg p-3">
          <p className="text-xs text-primary font-medium">
            Processing in progress... This may take a moment.
          </p>
        </div>
      )}
    </div>
  )
}
