'use client'

import { BookMarked, Microscope, BarChart3, Loader2 } from 'lucide-react'
import type { ResearchSummary } from '@/types'

interface SummaryDisplayProps {
  summary: ResearchSummary | null
  isLoading: boolean
}

const SECTION_ICONS = {
  abstract: BookMarked,
  methods: Microscope,
  results: BarChart3,
}

export default function SummaryDisplay({ summary, isLoading }: SummaryDisplayProps) {
  if (isLoading) {
    return (
      <div className="rounded-lg border border-border bg-card p-12 flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="w-8 h-8 text-primary animate-spin mx-auto mb-4" />
          <p className="text-sm text-muted-foreground">
            Generating summary...
          </p>
        </div>
      </div>
    )
  }

  if (!summary) {
    return (
      <div className="rounded-lg border border-border bg-card p-12 flex items-center justify-center">
        <div className="text-center">
          <BookMarked className="w-8 h-8 text-muted-foreground/50 mx-auto mb-4" />
          <p className="text-sm text-muted-foreground">
            Upload a document to see the summary
          </p>
        </div>
      </div>
    )
  }

  const sections = [
    {
      key: 'abstract' as const,
      title: 'Abstract',
      content: summary.abstract,
    },
    {
      key: 'methods' as const,
      title: 'Methods',
      content: summary.methods,
    },
    {
      key: 'results' as const,
      title: 'Results',
      content: summary.results,
    },
  ]

  return (
    <div className="space-y-4">
      {sections.map((section) => {
        const Icon = SECTION_ICONS[section.key]
        return (
          <div
            key={section.key}
            className="rounded-lg border border-border bg-card p-6 hover:border-primary/50 transition-colors"
          >
            <div className="flex items-start gap-3 mb-3">
              <div className="w-8 h-8 rounded-lg bg-primary/10 flex items-center justify-center flex-shrink-0">
                <Icon className="w-4 h-4 text-primary" />
              </div>
              <h3 className="font-semibold text-foreground">{section.title}</h3>
            </div>
            <p className="text-sm text-foreground/80 leading-relaxed">
              {section.content}
            </p>
          </div>
        )
      })}

      {/* Key Metrics */}
      {summary.keypoints && summary.keypoints.length > 0 && (
        <div className="rounded-lg border border-border bg-card p-6">
          <h3 className="font-semibold text-foreground mb-3">Key Points</h3>
          <ul className="space-y-2">
            {summary.keypoints.map((point, index) => (
              <li
                key={index}
                className="flex items-start gap-2 text-sm text-foreground/80"
              >
                <span className="text-primary font-semibold mt-0.5">•</span>
                <span>{point}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
