import { motion } from 'framer-motion'
import { Shield, ChevronRight } from 'lucide-react'

interface WelcomeScreenProps {
  onEnter: () => void
}

export default function WelcomeScreen({ onEnter }: WelcomeScreenProps) {
  return (
    <motion.div
      className="fixed inset-0 flex flex-col items-center justify-center bg-[#F5F5F7] z-50"
      initial={{ opacity: 1 }}
      exit={{
        opacity: 0,
        y: -50,
        transition: { duration: 0.5, ease: "easeInOut" }
      }}
    >
      {/* 极其细微的背景纹理 */}
      <div className="absolute inset-0 opacity-[0.03]">
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-black rounded-full blur-3xl" />
        <div className="absolute bottom-1/4 right-1/4 w-64 h-64 bg-black rounded-full blur-3xl" />
      </div>

      <motion.div
        className="relative z-10 flex flex-col items-center text-center px-8"
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{
          duration: 0.8,
          ease: [0.22, 1, 0.36, 1] // Apple 风格的贝塞尔曲线
        }}
      >
        {/* Logo */}
        <motion.div
          className="mb-8"
          initial={{ scale: 0.8, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ delay: 0.2, duration: 0.6 }}
        >
          <div className="w-24 h-24 bg-gradient-to-br from-gray-800 to-gray-900 rounded-[28px] flex items-center justify-center shadow-xl">
            <Shield className="w-12 h-12 text-white" strokeWidth={1.5} />
          </div>
        </motion.div>

        {/* 标题 */}
        <motion.h1
          className="text-5xl font-semibold text-gray-900 tracking-tight mb-3"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3, duration: 0.6 }}
        >
          Driver Status
        </motion.h1>

        {/* Slogan */}
        <motion.p
          className="text-xl text-gray-500 font-light mb-16"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.4, duration: 0.6 }}
        >
          智能驾驶员状态监控系统
        </motion.p>

        {/* 开始按钮 - 胶囊样式 */}
        <motion.button
          onClick={onEnter}
          className="group flex items-center gap-2 px-8 py-3.5
                     bg-black/5 hover:bg-black/10
                     border border-black/10 hover:border-black/20
                     rounded-full text-gray-800 font-medium
                     transition-all duration-300"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5, duration: 0.6 }}
          whileHover={{ scale: 1.03 }}
          whileTap={{ scale: 0.97 }}
        >
          <span>开始工作</span>
          <ChevronRight className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" />
        </motion.button>
      </motion.div>

      {/* 底部版权 */}
      <motion.p
        className="absolute bottom-8 text-xs text-gray-400"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.8 }}
      >
        Powered by YOLOv8 + CBAM
      </motion.p>
    </motion.div>
  )
}
