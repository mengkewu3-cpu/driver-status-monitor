import { motion } from 'framer-motion'
import { LayoutDashboard, Upload, BarChart3, Settings, Home } from 'lucide-react'
import { clsx } from 'clsx'

type FeatureType = 'offline' | 'report' | 'tuning'

interface DockProps {
  activeFeature?: FeatureType | null
  onNavigate?: (feature: FeatureType) => void
  onBack?: () => void
}

const navItems: { id: FeatureType; label: string; icon: typeof LayoutDashboard }[] = [
  { id: 'offline', label: '离线检测', icon: Upload },
  { id: 'report', label: '数据报告', icon: BarChart3 },
  { id: 'tuning', label: '模型调优', icon: Settings },
]

export default function Dock({ activeFeature, onNavigate, onBack }: DockProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: 20 }}
      transition={{ delay: 0.2 }}
      className="fixed bottom-6 left-0 right-0 mx-auto z-50"
      style={{ width: 'fit-content' }}
    >
      <div
        className={clsx(
          'flex items-center gap-1 lg:gap-2',
          'bg-white/70 backdrop-blur-xl',
          'shadow-2xl rounded-2xl',
          'border border-white/20',
          'p-2 lg:p-3'
        )}
      >
        {/* 返回首页按钮 */}
        <button
          onClick={onBack}
          className={clsx(
            'p-2.5 lg:p-3 rounded-xl',
            'text-gray-400 hover:text-gray-900',
            'hover:bg-gray-100/50',
            'transition-all duration-200',
            'active:scale-90'
          )}
          title="返回首页"
        >
          <Home size={20} />
        </button>

        {/* 分割线 */}
        <div className="w-px h-8 bg-gray-200 mx-1" />

        {/* 功能导航项 */}
        {navItems.map((item) => {
          const Icon = item.icon
          const isActive = activeFeature === item.id

          return (
            <button
              key={item.id}
              onClick={() => onNavigate?.(item.id)}
              className={clsx(
                'p-2.5 lg:p-3 rounded-xl',
                'transition-all duration-200',
                'active:scale-90',
                isActive
                  ? 'bg-gray-900 text-white shadow-lg'
                  : 'text-gray-400 hover:text-gray-900 hover:bg-gray-100/50'
              )}
              title={item.label}
            >
              <Icon size={20} />
            </button>
          )
        })}
      </div>
    </motion.div>
  )
}
