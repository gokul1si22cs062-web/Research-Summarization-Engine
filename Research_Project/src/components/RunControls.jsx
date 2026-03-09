import { FaPlay, FaStop, FaRedo, FaSeedling } from 'react-icons/fa';
import { motion } from 'framer-motion';

export default function RunControls() {
  return (
    <div className="bg-white rounded-xl shadow-md p-4 flex flex-col gap-2">
      <div className="flex items-center gap-2 mb-2">
        <FaPlay className="text-xl text-green-500" />
        <span className="font-semibold text-gray-700">Run Controls</span>
      </div>
      <div className="flex gap-3 mt-2">
        <motion.button whileTap={{ scale: 0.95 }} className="bg-green-500 text-white px-4 py-2 rounded shadow hover:bg-green-600">
          <FaPlay /> Start
        </motion.button>
        <motion.button whileTap={{ scale: 0.95 }} className="bg-red-500 text-white px-4 py-2 rounded shadow hover:bg-red-600">
          <FaStop /> Stop
        </motion.button>
        <motion.button whileTap={{ scale: 0.95 }} className="bg-blue-500 text-white px-4 py-2 rounded shadow hover:bg-blue-600">
          <FaRedo /> Reset
        </motion.button>
        <motion.button whileTap={{ scale: 0.95 }} className="bg-yellow-500 text-white px-4 py-2 rounded shadow hover:bg-yellow-600">
          <FaSeedling /> Seed
        </motion.button>
      </div>
      <div className="text-xs text-gray-400 mt-2">Control the run and assign seed.</div>
    </div>
  );
}
