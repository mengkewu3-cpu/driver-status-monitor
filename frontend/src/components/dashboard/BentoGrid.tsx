import { ReactNode } from 'react'
import { clsx } from 'clsx'

interface BentoGridProps {
  children: ReactNode
  className?: string
}

export default function BentoGrid({ children, className }: BentoGridProps) {
  return (
    <div
      className={clsx(
        'grid grid-cols-1 md:grid-cols-2 gap-4 lg:gap-6',
        className
      )}
    >
      {children}
    </div>
  )
}

// 网格项组件 - 用于控制卡片在网格中的位置
interface BentoItemProps {
  children: ReactNode
  /** 占据的列数 - md 断点以上生效 */
  colSpan?: 1 | 2
  /** 占据的行数 */
  rowSpan?: 1 | 2
  className?: string
}

export function BentoItem({
  children,
  colSpan = 1,
  rowSpan = 1,
  className
}: BentoItemProps) {
  return (
    <div
      className={clsx(
        colSpan === 2 && 'md:col-span-2',
        rowSpan === 2 && 'row-span-2',
        className
      )}
    >
      {children}
    </div>
  )
}
