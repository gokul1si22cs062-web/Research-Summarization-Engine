import { FaUserFriends } from 'react-icons/fa';

export default function AgentPanel() {
  return (
    <div className="bg-white rounded-xl shadow-md p-4 flex flex-col gap-2">
      <div className="flex items-center gap-2 mb-2">
        <FaUserFriends className="text-xl text-blue-500" />
        <span className="font-semibold text-gray-700">Agent Panel</span>
      </div>
      <div className="text-sm text-gray-600">Active Agent: <span className="font-bold text-blue-700">Agent 1</span></div>
      <ul className="mt-2">
        <li className="text-gray-700">Agent 1 (Extractor)</li>
        <li className="text-gray-700">Agent 2 (Summarizer)</li>
        <li className="text-gray-700">Agent 3 (Evaluator)</li>
      </ul>
    </div>
  );
}
