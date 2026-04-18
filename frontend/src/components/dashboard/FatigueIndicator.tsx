import { motion, AnimatePresence } from 'framer-motion'
import { FatigueLevel } from '../../hooks/useFatigueLevel'

const levelConfig: Record<FatigueLevel, { label: string; color: string; text: string }> = {
  0: { label: '清醒', color: '#22C55E', text: '状态良好' },
  1: { label: '轻度疲劳', color: '#EAB308', text: '请注意休息' },
  2: { label: '中度疲劳', color: '#F97316', text: '建议立即休息' },
  3: { label: '严重疲劳', color: '#EF4444', text: '危险！请立即停车' },
}

interface Props {
  level: FatigueLevel
  recentEvents: { yawn: number; drowsy: number; headDrop: number }
}

export default function FatigueIndicator({ level, recentEvents }: Props) {
  const config = levelConfig[level]

  return (
    <div className="flex flex-col gap-1.5 p-3 bg-black/50 backdrop-blur-sm rounded-xl text-white min-w-[140px]">
      <span className="text-[10px] text-white/60 uppercase tracking-wider font-semibold">
        疲劳等级
      </span>

      {/* 四格进度条 */}
      <div className="flex gap-1">
        {([0, 1, 2, 3] as const).map((l) => (
          <motion.div
            key={l}
            className="h-2 flex-1 rounded-full"
            animate={{
              backgroundColor: l <= level ? levelConfig[l].color : 'rgba(255,255,255,0.15)',
              scale: l === level ? [1, 1.15, 1] : 1,
            }}
            transition={
              l === level
                ? { repeat: Infinity, duration: 1.5 }
                : { duration: 0.2 }
            }
          />
        ))}
      </div>

      {/* 等级文字 */}
      <div className="flex items-center justify-between">
        <span className="text-sm font-bold" style={{ color: config.color }}>
          L{level} · {config.label}
        </span>
      </div>

      {/* 事件统计 */}
      <div className="flex gap-2 text-[10px] text-white/50">
        <span>哈欠 ×{recentEvents.yawn}</span>
        <span>闭眼 ×{recentEvents.drowsy}</span>
        <span>低头 ×{recentEvents.headDrop}</span>
      </div>

      {/* L2/L3 预警提示 */}
      <AnimatePresence>
        {level >= 2 && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="text-[11px] font-semibold mt-1 px-2 py-1 rounded-lg text-center"
            style={{ backgroundColor: config.color + '33', color: config.color }}
          >
            ⚠ {config.text}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
