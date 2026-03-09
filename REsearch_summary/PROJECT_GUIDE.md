# Research Summarization Engine - Frontend

## Project Overview

This is a modern, visually appealing frontend for the **Research Summarization Engine** - an intelligent document analysis and summarization system using agentic AI processing.

## Key Features

✅ **Modern Design** - Clean, minimalist UI with professional styling using Tailwind CSS
✅ **Responsive Layout** - Mobile-first design that adapts to all screen sizes
✅ **Document Upload** - Drag-and-drop file upload with visual feedback
✅ **Agent Visualization** - Real-time state machine showing 5-stage processing pipeline
✅ **Summary Display** - Section-wise breakdown (Abstract, Methods, Results)
✅ **Metrics Dashboard** - Multiple interactive charts using Recharts
✅ **Interaction Logs** - Real-time system interaction logging
✅ **Dark Mode Support** - Built-in light and dark theme support

## Project Structure

```
├── app/
│   ├── page.tsx              # Main dashboard page (client component)
│   ├── layout.tsx            # Root layout with metadata
│   └── globals.css           # Design tokens & Tailwind config
│
├── components/
│   ├── Header.tsx            # Header with branding
│   ├── DocumentUpload.tsx    # File upload interface
│   ├── AgentPanel.tsx        # Agent state machine visualization
│   ├── SummaryDisplay.tsx    # Section-wise summary cards
│   ├── MetricsDashboard.tsx  # Interactive charts & metrics
│   └── InteractionLogs.tsx   # System interaction logs
│
├── hooks/
│   └── useResearchAgent.ts   # Main agent logic & state management
│
├── types/
│   └── index.ts              # TypeScript type definitions
│
└── public/                   # Static assets
```

## Component Architecture

### Page (page.tsx)
- Main dashboard layout using a responsive 3-column grid
- Manages tab switching between Summary and Metrics views
- Integrates all child components

### Components

**Header.tsx**
- Fixed header with project branding
- Icon and descriptive subtitle
- Clean, professional styling

**DocumentUpload.tsx**
- Drag-and-drop file upload area
- File type validation (PDF, TXT, DOCX)
- Displays selected file name and status
- Disabled state during processing

**AgentPanel.tsx**
- Visualizes the 5-stage processing pipeline:
  1. Idle → 2. Extracting → 3. Analyzing → 4. Processing → 5. Complete
- Shows current state badge with color coding
- Displays state description and visual flow
- Pulsing animation during active processing

**SummaryDisplay.tsx**
- Three section cards: Abstract, Methods, Results
- Icon-based section identification
- Key points list with bullet formatting
- Loading and empty states

**MetricsDashboard.tsx**
- 3 stat cards: Compression Ratio, Keywords Extracted, Total Time
- 4 interactive Recharts visualizations:
  - Bar chart: Content Compression
  - Bar chart: Processing Stages
  - Pie chart: Keyword Coverage
  - Timeline: Performance breakdown

**InteractionLogs.tsx**
- Scrollable log display with timestamps
- Color-coded message types (info, success, error, progress)
- Icon-based type indicators
- Empty state message

## Design System

### Color Palette
- **Primary**: Deep blue (#7C5CEF equivalent in oklch) - Brand color
- **Secondary**: Light blue-gray - Supporting elements
- **Accent**: Medium blue-purple - Highlight elements
- **Neutrals**: White, light gray, dark gray, black - Text and backgrounds

### Typography
- Font family: System default (Geist if specified)
- Headings: Bold weights (600-700)
- Body: Regular weight with 1.4-1.6 line height
- Consistent sizing scale

### Spacing
- Uses Tailwind CSS spacing scale
- Rounded corners: 0.5rem (8px)
- Gap between components: 1.5rem (24px)

### Interactive Elements
- Smooth transitions (200-300ms)
- Hover states with color changes
- Loading spinners for async operations
- Color-coded status indicators

## Usage

### Uploading a Document

1. Click or drag a file to the upload area
2. The system accepts PDF, TXT, or DOCX files
3. Processing begins automatically
4. Watch the agent state progress through the pipeline
5. View summary and metrics when complete

### Navigation

- **Summary Tab** - View structured document summary
- **Metrics & Logs Tab** - See performance metrics and interaction logs

## Mock Agent Logic

The `useResearchAgent` hook simulates the complete agentic workflow:

1. **Extraction** (500ms) - Extract text and structure
2. **Analysis** (2000ms total) - Identify sections
3. **Processing** (4000ms total) - Generate summary with NLP
4. **Complete** (6500ms total) - Final summary & metrics

Real implementation would integrate with actual NLP models and document processing services.

## Technology Stack

- **Framework**: Next.js 16 (App Router)
- **UI Components**: shadcn/ui + Radix UI
- **Styling**: Tailwind CSS v4
- **Charts**: Recharts
- **Icons**: Lucide React
- **Type Safety**: TypeScript
- **State Management**: React Hooks (useState, useCallback)

## Development

```bash
# Install dependencies
pnpm install

# Run development server
pnpm dev

# Build for production
pnpm build

# Start production server
pnpm start
```

## Features for Demonstration

- Professional, modern interface suitable for project evaluation
- Realistic mock data showing actual processing workflow
- Comprehensive metrics and analytics dashboard
- Smooth animations and transitions
- Responsive design working on all devices
- Dark mode support for different viewing conditions

## Future Enhancements

- Integration with real NLP backend API
- Multiple document comparison
- Export summaries as PDF
- Saved document history
- User authentication
- Document editing capabilities
- Advanced filtering and search

## Notes

This frontend is fully functional as a demonstration application. The mock agent logic provides realistic timing and data that simulates the actual research summarization process. When connected to a real backend, simply replace the mock data in `useResearchAgent.ts` with actual API calls.
