import { clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'

interface SkeletonProps {
  className?: string
  variant?: 'text' | 'circular' | 'rectangular'
  width?: string | number
  height?: string | number
}

export default function Skeleton({
  className,
  variant = 'rectangular',
  width,
  height
}: SkeletonProps) {
  const baseStyles = 'animate-pulse bg-gray-200'

  const variants = {
    text: 'rounded',
    circular: 'rounded-full',
    rectangular: 'rounded-apple'
  }

  return (
    <div
      className={twMerge(clsx(baseStyles, variants[variant], className))}
      style={{ width, height }}
    />
  )
}

// Pre-built skeleton variants for common use cases
export function SkeletonCard() {
  return (
    <div className="bg-white rounded-apple-lg p-6 shadow-apple">
      <Skeleton height={200} className="mb-4" />
      <Skeleton height={20} className="w-3/4 mb-2" />
      <Skeleton height={16} className="w-1/2" />
    </div>
  )
}

export function SkeletonText({ lines = 3 }: { lines?: number }) {
  return (
    <div className="space-y-2">
      {Array.from({ length: lines }).map((_, i) => (
        <Skeleton
          key={i}
          height={16}
          className={i === lines - 1 ? 'w-2/3' : 'w-full'}
        />
      ))}
    </div>
  )
}
