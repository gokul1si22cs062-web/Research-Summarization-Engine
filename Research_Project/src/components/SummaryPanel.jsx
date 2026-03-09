import { FaRegFileAlt } from 'react-icons/fa';

export default function SummaryPanel() {
  return (
    <div className="bg-white rounded-xl shadow-md p-4 flex flex-col gap-2">
      <div className="flex items-center gap-2 mb-2">
        <FaRegFileAlt className="text-xl text-purple-500" />
        <span className="font-semibold text-gray-700">Section-wise Summary</span>
      </div>
      <div className="text-sm text-gray-600">
        <strong>Abstract:</strong> This study explores agentic summarization...
      </div>
      <div className="text-sm text-gray-600">
        <strong>Methods:</strong> Agents extract keywords and generate summaries...
      </div>
      <div className="text-sm text-gray-600">
        <strong>Results:</strong> Achieved high compression and coverage...
      </div>
      <div className="text-xs text-gray-400 mt-2">Section summaries will appear here.</div>
    </div>
  );
}
