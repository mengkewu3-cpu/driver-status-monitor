import { motion } from 'framer-motion'
import { ReactNode } from 'react'
import { clsx } from 'clsx'

interface BentoCardProps {
  id: string
  title: string
  icon: ReactNode
  children: ReactNode
  className?: string
  onClick?: () => void
  isFullScreen?: boolean
}

export default function BentoCard({
  id,
  title,
  icon,
  children,
  className,
  onClick,
  isFullScreen = false
}: BentoCardProps) {
  if (isFullScreen) {
    return (
      <motion.div
        layoutId={`card-${id}`}
        className={clsx(
          'fixed inset-0 bg-white/60 backdrop-blur-md overflow-hidden',
          className
        )}
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
      >
        <div className="h-full flex flex-col p-6 lg:p-8">
          {/* 顶部标题栏 */}
          <div className="flex items-center gap-3 mb-4">
            <div className="p-2 bg-gray-900/10 rounded-xl">
              {icon}
            </div>
            <h2 className="text-xl font-semibold text-gray-900">{title}</h2>
          </div>
          {/* 内容区域 - 允许滚动 */}
          <div className="flex-1 overflow-y-auto overflow-x-hidden pb-20">
            {children}
          </div>
        </div>
      </motion.div>
    )
  }

  return (
    <motion.div
      layoutId={`card-${id}`}
      onClick={onClick}
      className={clsx(
        'rounded-3xl bg-white/60 backdrop-blur-md',
        'cursor-pointer transition-all duration-300',
        'hover:bg-white/80',
        'flex flex-col h-full overflow-hidden min-h-0',
        className
      )}
      whileHover={{ scale: 1.02 }}
      whileTap={{ scale: 0.98 }}
    >
      {/* 卡片头部 */}
      <div className="flex items-center gap-2 px-4 py-3">
        <div className="p-2 bg-gray-900/10 rounded-xl text-gray-900">
          {icon}
        </div>
        <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
      </div>

      {/* 卡片内容 */}
      <div className="flex-1 px-4 pb-3 pt-0 min-h-0 overflow-hidden">
        {children}
      </div>
    </motion.div>
  )
}
