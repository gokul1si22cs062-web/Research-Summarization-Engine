import { useState } from 'react'
import reactLogo from './assets/react.svg'
import viteLogo from '/vite.svg'
import './App.css'

import Header from './components/Header';
import AgentPanel from './components/AgentPanel';
import StateMachinePanel from './components/StateMachinePanel';
import InteractionLogPanel from './components/InteractionLogPanel';
import MetricsDashboard from './components/MetricsDashboard';
import SummaryPanel from './components/SummaryPanel';
import RunControls from './components/RunControls';

export default function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-100 to-purple-200 p-4">
      <Header />
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-6">
        <AgentPanel />
        <StateMachinePanel />
        <InteractionLogPanel />
        <MetricsDashboard />
        <SummaryPanel />
        <RunControls />
      </div>
    </div>
  );
}
