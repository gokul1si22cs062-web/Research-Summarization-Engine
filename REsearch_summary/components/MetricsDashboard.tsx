'use client'

import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts'
import { TrendingUp, Zap, Clock } from 'lucide-react'
import type { ProcessingMetrics } from '@/types'

interface MetricsDashboardProps {
  metrics: ProcessingMetrics | null
}

export default function MetricsDashboard({ metrics }: MetricsDashboardProps) {
  if (!metrics) {
    return (
      <div className="rounded-lg border border-border bg-card p-12 flex items-center justify-center">
        <p className="text-sm text-muted-foreground">
          Metrics will appear after processing
        </p>
      </div>
    )
  }

  const compressionData = [
    { name: 'Original', value: metrics.originalLength },
    { name: 'Summary', value: metrics.summaryLength },
  ]

  const processingData = [
    { stage: 'Extract', time: metrics.extractionTime },
    { stage: 'Analyze', time: metrics.analysisTime },
    { stage: 'Summarize', time: metrics.summarizationTime },
  ]

  const keywordData = [
    { name: 'Extracted', value: metrics.keywordsExtracted },
    { name: 'Coverage', value: Math.round((metrics.keywordCoverage * 100) / metrics.keywordsExtracted) },
  ]

  const COLORS = ['hsl(var(--primary))', 'hsl(var(--accent))']

  return (
    <div className="space-y-6">
      {/* Top Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <StatCard
          icon={TrendingUp}
          title="Compression Ratio"
          value={`${(metrics.compressionRatio * 100).toFixed(1)}%`}
          subtitle="Original to summary"
        />
        <StatCard
          icon={Zap}
          title="Keywords Extracted"
          value={metrics.keywordsExtracted}
          subtitle={`${(metrics.keywordCoverage * 100).toFixed(1)}% coverage`}
        />
        <StatCard
          icon={Clock}
          title="Total Time"
          value={`${(metrics.totalProcessingTime / 1000).toFixed(2)}s`}
          subtitle="End-to-end processing"
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Compression Chart */}
        <div className="rounded-lg border border-border bg-card p-6">
          <h3 className="font-semibold text-foreground mb-4">Content Compression</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={compressionData}>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
              <XAxis stroke="hsl(var(--muted-foreground))" />
              <YAxis stroke="hsl(var(--muted-foreground))" />
              <Tooltip
                contentStyle={{
                  backgroundColor: 'hsl(var(--card))',
                  border: '1px solid hsl(var(--border))',
                }}
              />
              <Bar
                dataKey="value"
                fill="hsl(var(--primary))"
                radius={[8, 8, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Processing Time Chart */}
        <div className="rounded-lg border border-border bg-card p-6">
          <h3 className="font-semibold text-foreground mb-4">Processing Stages</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={processingData}>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
              <XAxis stroke="hsl(var(--muted-foreground))" />
              <YAxis stroke="hsl(var(--muted-foreground))" />
              <Tooltip
                contentStyle={{
                  backgroundColor: 'hsl(var(--card))',
                  border: '1px solid hsl(var(--border))',
                }}
              />
              <Bar
                dataKey="time"
                fill="hsl(var(--accent))"
                radius={[8, 8, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Keyword Coverage */}
        <div className="rounded-lg border border-border bg-card p-6">
          <h3 className="font-semibold text-foreground mb-4">Keyword Coverage</h3>
          <ResponsiveContainer width="100%" height={250}>
            <PieChart>
              <Pie
                data={keywordData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, value }) => `${name}: ${value}`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {COLORS.map((color, index) => (
                  <Cell key={`cell-${index}`} fill={color} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{
                  backgroundColor: 'hsl(var(--card))',
                  border: '1px solid hsl(var(--border))',
                }}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Timeline */}
        <div className="rounded-lg border border-border bg-card p-6">
          <h3 className="font-semibold text-foreground mb-4">
            Performance Timeline
          </h3>
          <div className="space-y-3">
            {processingData.map((stage, index) => (
              <div key={index}>
                <div className="flex justify-between mb-1">
                  <span className="text-sm font-medium text-foreground">
                    {stage.stage}
                  </span>
                  <span className="text-sm text-muted-foreground">
                    {stage.time}ms
                  </span>
                </div>
                <div className="w-full bg-border rounded-full h-2">
                  <div
                    className="bg-primary h-2 rounded-full transition-all"
                    style={{
                      width: `${(stage.time / metrics.totalProcessingTime) * 100}%`,
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

interface StatCardProps {
  icon: React.ComponentType<{ className: string }>
  title: string
  value: string | number
  subtitle: string
}

function StatCard({ icon: Icon, title, value, subtitle }: StatCardProps) {
  return (
    <div className="rounded-lg border border-border bg-card p-4">
      <div className="flex items-start justify-between mb-2">
        <h3 className="font-medium text-foreground">{title}</h3>
        <Icon className="w-4 h-4 text-primary" />
      </div>
      <p className="text-2xl font-bold text-foreground mb-1">{value}</p>
      <p className="text-xs text-muted-foreground">{subtitle}</p>
    </div>
  )
}
