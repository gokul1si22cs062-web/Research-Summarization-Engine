'use client'

import { useState, useRef } from 'react'
import { Upload, FileText, Loader2 } from 'lucide-react'

interface DocumentUploadProps {
  onUpload: (file: File) => void
  isProcessing: boolean
  documentName: string | null
}

export default function DocumentUpload({
  onUpload,
  isProcessing,
  documentName,
}: DocumentUploadProps) {
  const [isDragging, setIsDragging] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleDragEnter = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(true)
  }

  const handleDragLeave = () => {
    setIsDragging(false)
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
    const files = e.dataTransfer.files
    if (files.length > 0) {
      onUpload(files[0])
    }
  }

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.currentTarget.files
    if (files && files.length > 0) {
      onUpload(files[0])
    }
  }

  return (
    <div className="space-y-4">
      <div
        onDragEnter={handleDragEnter}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        className={`relative border-2 border-dashed rounded-lg p-8 text-center transition-all cursor-pointer ${
          isDragging
            ? 'border-primary bg-primary/5'
            : 'border-border hover:border-primary/50'
        } ${isProcessing ? 'opacity-50 pointer-events-none' : ''}`}
        onClick={() => fileInputRef.current?.click()}
      >
        <input
          ref={fileInputRef}
          type="file"
          onChange={handleFileSelect}
          className="hidden"
          accept=".pdf,.txt,.docx"
          disabled={isProcessing}
        />

        <div className="flex justify-center mb-3">
          {isProcessing ? (
            <Loader2 className="w-8 h-8 text-primary animate-spin" />
          ) : (
            <Upload className="w-8 h-8 text-muted-foreground" />
          )}
        </div>

        <h3 className="font-semibold text-foreground mb-1">
          {isProcessing ? 'Processing...' : 'Upload Research Paper'}
        </h3>
        <p className="text-sm text-muted-foreground">
          Drag and drop or click to select
        </p>
        <p className="text-xs text-muted-foreground mt-2">
          PDF, TXT, or DOCX files
        </p>
      </div>

      {documentName && (
        <div className="bg-secondary rounded-lg p-4 flex items-start gap-3">
          <FileText className="w-5 h-5 text-accent mt-0.5 flex-shrink-0" />
          <div className="min-w-0">
            <p className="text-sm font-medium text-foreground truncate">
              {documentName}
            </p>
            <p className="text-xs text-muted-foreground">
              {isProcessing ? 'Processing document...' : 'Ready for analysis'}
            </p>
          </div>
        </div>
      )}
    </div>
  )
}
