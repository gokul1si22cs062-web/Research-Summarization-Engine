'use client'

import { useState } from 'react'
import Header from '@/components/Header'
import DocumentUpload from '@/components/DocumentUpload'
import AgentPanel from '@/components/AgentPanel'
import SummaryDisplay from '@/components/SummaryDisplay'
import MetricsDashboard from '@/components/MetricsDashboard'
import InteractionLogs from '@/components/InteractionLogs'
import { useResearchAgent } from '@/hooks/useResearchAgent'

export default function Home() {
  const [activeTab, setActiveTab] = useState<'overview' | 'detailed'>('overview')
  const {
    isProcessing,
    documentName,
    agentState,
    summary,
    metrics,
    interactionLogs,
    handleDocumentUpload,
  } = useResearchAgent()

  return (
    <div className="min-h-screen bg-background">
      <Header />

      <main className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column - Document Upload & Control */}
          <div className="lg:col-span-1">
            <DocumentUpload
              onUpload={handleDocumentUpload}
              isProcessing={isProcessing}
              documentName={documentName}
            />
          </div>

          {/* Middle & Right Columns - Main Content */}
          <div className="lg:col-span-2">
            {/* Agent & State Info */}
            <AgentPanel
              agentState={agentState}
              isProcessing={isProcessing}
            />

            {/* Tabs for different views */}
            <div className="mt-6 flex gap-2 border-b border-border">
              <button
                onClick={() => setActiveTab('overview')}
                className={`px-4 py-2 font-medium transition-colors ${
                  activeTab === 'overview'
                    ? 'border-b-2 border-primary text-primary'
                    : 'text-muted-foreground hover:text-foreground'
                }`}
              >
                Summary
              </button>
              <button
                onClick={() => setActiveTab('detailed')}
                className={`px-4 py-2 font-medium transition-colors ${
                  activeTab === 'detailed'
                    ? 'border-b-2 border-primary text-primary'
                    : 'text-muted-foreground hover:text-foreground'
                }`}
              >
                Metrics & Logs
              </button>
            </div>

            {/* Content based on active tab */}
            <div className="mt-6">
              {activeTab === 'overview' && (
                <SummaryDisplay
                  summary={summary}
                  isLoading={isProcessing}
                />
              )}
              {activeTab === 'detailed' && (
                <>
                  <MetricsDashboard metrics={metrics} />
                  <div className="mt-6">
                    <InteractionLogs logs={interactionLogs} />
                  </div>
                </>
              )}
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
