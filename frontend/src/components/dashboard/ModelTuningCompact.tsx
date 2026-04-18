import { motion } from 'framer-motion'
import { Settings, SlidersHorizontal } from 'lucide-react'

interface ModelTuningCompactProps {
  onClick?: () => void
}

export default function ModelTuningCompact({ onClick }: ModelTuningCompactProps) {
  return (
    <motion.button
      type="button"
      onClick={onClick}
      className="h-full rounded-2xl bg-white/50 border border-gray-200/50 backdrop-blur-sm px-4 py-3 flex flex-col items-center justify-center gap-2 overflow-hidden relative group text-left transition-all duration-300 hover:bg-white/80 hover:border-gray-300/70"
      whileHover={{ scale: 1.01 }}
      whileTap={{ scale: 0.98 }}
    >
      <div className="absolute top-0 right-0 w-24 h-24 bg-indigo-400/10 blur-2xl rounded-full transition-transform duration-700 group-hover:scale-150" />
      <div className="absolute right-[-18%] bottom-[-25%] opacity-[0.04] transition-all duration-700 group-hover:scale-110 pointer-events-none">
        <Settings size={96} />
      </div>

      <div className="relative z-10 p-2.5 bg-gray-900/10 rounded-xl text-gray-900">
        <SlidersHorizontal size={20} />
      </div>
      <div className="relative z-10 text-center">
        <p className="text-sm font-semibold text-gray-900">模型调参</p>
        <p className="text-[10px] text-gray-400 mt-1">点击进入完整配置</p>
      </div>
      <span className="relative z-10 px-3 py-1 rounded-md bg-gray-900 text-white text-[10px] font-medium shadow-sm">
        打开面板
      </span>
    </motion.button>
  )
}
