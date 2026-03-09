'use client'

import { AlertCircle, CheckCircle2, Info, Clock } from 'lucide-react'
import type { InteractionLog } from '@/types'

interface InteractionLogsProps {
  logs: InteractionLog[]
}

const LOG_ICONS = {
  info: Info,
  success: CheckCircle2,
  error: AlertCircle,
  progress: Clock,
}

const LOG_COLORS = {
  info: 'bg-blue-100 text-blue-700 dark:bg-blue-900 dark:text-blue-300',
  success: 'bg-green-100 text-green-700 dark:bg-green-900 dark:text-green-300',
  error: 'bg-red-100 text-red-700 dark:bg-red-900 dark:text-red-300',
  progress: 'bg-yellow-100 text-yellow-700 dark:bg-yellow-900 dark:text-yellow-300',
}

export default function InteractionLogs({ logs }: InteractionLogsProps) {
  if (logs.length === 0) {
    return (
      <div className="rounded-lg border border-border bg-card p-8 flex items-center justify-center">
        <div className="text-center">
          <Clock className="w-8 h-8 text-muted-foreground/50 mx-auto mb-3" />
          <p className="text-sm text-muted-foreground">
            No interactions logged yet
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="rounded-lg border border-border bg-card p-6">
      <h2 className="font-semibold text-foreground mb-4">System Interactions</h2>

      <div className="space-y-3 max-h-96 overflow-y-auto">
        {logs.map((log, index) => {
          const Icon = LOG_ICONS[log.type]
          const colorClass = LOG_COLORS[log.type]

          return (
            <div
              key={index}
              className="flex items-start gap-3 pb-3 border-b border-border last:border-b-0"
            >
              <div
                className={`w-6 h-6 rounded-full flex items-center justify-center flex-shrink-0 ${colorClass}`}
              >
                <Icon className="w-4 h-4" />
              </div>

              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-foreground">
                  {log.message}
                </p>
                {log.details && (
                  <p className="text-xs text-muted-foreground mt-0.5">
                    {log.details}
                  </p>
                )}
              </div>

              <span className="text-xs text-muted-foreground flex-shrink-0">
                {new Date(log.timestamp).toLocaleTimeString()}
              </span>
            </div>
          )
        })}
      </div>
    </div>
  )
}
