import { FaProjectDiagram } from 'react-icons/fa';

export default function StateMachinePanel() {
  return (
    <div className="bg-white rounded-xl shadow-md p-4 flex flex-col gap-2">
      <div className="flex items-center gap-2 mb-2">
        <FaProjectDiagram className="text-xl text-green-500" />
        <span className="font-semibold text-gray-700">State Machine Panel</span>
      </div>
      <div className="text-sm text-gray-600">Current State: <span className="font-bold text-green-700">Extracting</span></div>
      <ul className="mt-2">
        <li className="text-gray-700">Idle → Extracting → Summarizing → Evaluating → Completed</li>
      </ul>
      <div className="text-xs text-gray-400 mt-2">Transition history will appear here.</div>
    </div>
  );
}
