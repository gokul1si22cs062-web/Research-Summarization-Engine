import { FaComments } from 'react-icons/fa';

export default function InteractionLogPanel() {
  return (
    <div className="bg-white rounded-xl shadow-md p-4 flex flex-col gap-2">
      <div className="flex items-center gap-2 mb-2">
        <FaComments className="text-xl text-pink-500" />
        <span className="font-semibold text-gray-700">Interaction Log Panel</span>
      </div>
      <ul className="mt-2 text-xs text-gray-600">
        <li>[12:01] Agent 1: Extracted keywords</li>
        <li>[12:02] Agent 2: Generated summary</li>
        <li>[12:03] Agent 3: Evaluated results</li>
      </ul>
      <div className="text-xs text-gray-400 mt-2">Full log will appear here.</div>
    </div>
  );
}
