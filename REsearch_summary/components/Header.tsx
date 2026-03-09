import { BookOpen } from 'lucide-react'

export default function Header() {
  return (
    <header className="border-b border-border bg-card">
      <div className="container mx-auto px-4 py-6">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-primary flex items-center justify-center">
            <BookOpen className="w-6 h-6 text-primary-foreground" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-foreground">
              Research Summarization Engine
            </h1>
            <p className="text-sm text-muted-foreground">
              Intelligent document analysis and summarization
            </p>
          </div>
        </div>
      </div>
    </header>
  )
}
