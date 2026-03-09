import { FaChartBar } from 'react-icons/fa';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

const data = [
  { name: 'Compression', value: 0.65 },
  { name: 'Keyword Coverage', value: 0.85 },
  { name: 'Processing Time', value: 1.2 },
];

export default function MetricsDashboard() {
  return (
    <div className="bg-white rounded-xl shadow-md p-4 flex flex-col gap-2">
      <div className="flex items-center gap-2 mb-2">
        <FaChartBar className="text-xl text-yellow-500" />
        <span className="font-semibold text-gray-700">Metrics Dashboard</span>
      </div>
      <ResponsiveContainer width="100%" height={150}>
        <BarChart data={data}>
          <XAxis dataKey="name" fontSize={12} />
          <YAxis fontSize={12} />
          <Tooltip />
          <Bar dataKey="value" fill="#8884d8" radius={[8, 8, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
      <div className="text-xs text-gray-400 mt-2">Quantitative metrics will be visualized here.</div>
    </div>
  );
}
