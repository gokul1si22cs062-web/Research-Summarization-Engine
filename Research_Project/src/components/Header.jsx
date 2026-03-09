import { FaBookOpen } from 'react-icons/fa';

export default function Header() {
  return (
    <header className="flex items-center justify-between bg-white rounded-xl shadow-md p-6 mb-4">
      <div className="flex items-center gap-3">
        <FaBookOpen className="text-3xl text-purple-600" />
        <h1 className="text-2xl font-bold text-gray-800">Research Summarization Engine</h1>
      </div>
      <span className="text-sm text-gray-500">Multi-Agent System Demo</span>
    </header>
  );
}
