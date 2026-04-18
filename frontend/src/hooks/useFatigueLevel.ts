import { useRef, useState, useCallback, useEffect } from 'react'

export type FatigueLevel = 0 | 1 | 2 | 3
type FatigueEventType = 'yawn' | 'drowsy' | 'head_drop'

interface FatigueEvent {
  type: FatigueEventType
  timestamp: number // Date.now()
}

const WINDOW_MS = 5 * 60 * 1000       // 5 分钟滑动窗口
const ALERT_COOLDOWN_MS = 60_000      // 同等级预警 60 秒冷却
const INITIAL_SCORE = 100
const RECOVERY_DELAY_MS = 15_000      // 15 秒无疲劳事件后开始恢复
const RECOVERY_INTERVAL_MS = 5_000    // 每 5 秒恢复一次
const RECOVERY_STEP = 2

const FATIGUE_DEDUCTION: Record<FatigueEventType, number> = {
  yawn: 6,
  drowsy: 14,
  head_drop: 18,
}

const EVENT_COOLDOWN_MS: Record<FatigueEventType, number> = {
  yawn: 8_000,
  drowsy: 4_000,
  head_drop: 5_000,
}

function clampScore(score: number) {
  return Math.max(0, Math.min(INITIAL_SCORE, score))
}

function deriveLevel(score: number): FatigueLevel {
  if (score >= 85) return 0
  if (score >= 70) return 1
  if (score >= 50) return 2
  return 3
}

function normalizeFatigueClass(className: string): FatigueEventType | null {
  const raw = className.trim().toLowerCase().replace(/-/g, '_')

  if (raw === 'yawn') return 'yawn'
  if (raw === 'fatigue' || raw === 'drowsy') return 'drowsy'
  if (raw === 'head_drop' || raw === 'head drop' || raw === 'headdrop') return 'head_drop'

  return null
}

export function useFatigueLevel() {
  const eventsRef = useRef<FatigueEvent[]>([])
  const lastDeductRef = useRef<Partial<Record<FatigueEventType, number>>>({})
  const lastFatigueEventAtRef = useRef(0)
  const scoreRef = useRef(INITIAL_SCORE)
  const [level, setLevel] = useState<FatigueLevel>(0)
  const [score, setScore] = useState(INITIAL_SCORE)
  const [recentEvents, setRecentEvents] = useState<{
    yawn: number
    drowsy: number
    headDrop: number
  }>({ yawn: 0, drowsy: 0, headDrop: 0 })
  const lastAlertRef = useRef<Record<number, number>>({})

  // 清理过期事件（超过 5 分钟）
  const pruneOld = useCallback(() => {
    const cutoff = Date.now() - WINDOW_MS
    eventsRef.current = eventsRef.current.filter(e => e.timestamp > cutoff)
  }, [])

  const refreshRecentEvents = useCallback(() => {
    pruneOld()
    const events = eventsRef.current

    const yawnCount = events.filter(e => e.type === 'yawn').length
    const drowsyCount = events.filter(e => e.type === 'drowsy').length
    const headDropCount = events.filter(e => e.type === 'head_drop').length

    setRecentEvents({ yawn: yawnCount, drowsy: drowsyCount, headDrop: headDropCount })
  }, [pruneOld])

  useEffect(() => {
    const timer = window.setInterval(() => {
      refreshRecentEvents()

      const now = Date.now()
      if (!lastFatigueEventAtRef.current || now - lastFatigueEventAtRef.current < RECOVERY_DELAY_MS) {
        return
      }

      setScore(prev => {
        if (prev >= INITIAL_SCORE) return prev

        const nextScore = clampScore(prev + RECOVERY_STEP)
        scoreRef.current = nextScore
        setLevel(deriveLevel(nextScore))
        return nextScore
      })
    }, RECOVERY_INTERVAL_MS)

    return () => window.clearInterval(timer)
  }, [refreshRecentEvents])

  // 接收新的检测结果（在 ws.onmessage 中调用）
  const pushDetections = useCallback((detections: { class_name: string }[]) => {
    const now = Date.now()
    let totalDeduction = 0

    for (const det of detections) {
      const normalized = normalizeFatigueClass(det.class_name)
      if (!normalized) continue

      const lastDeductAt = lastDeductRef.current[normalized] || 0
      if (now - lastDeductAt < EVENT_COOLDOWN_MS[normalized]) continue

      lastDeductRef.current[normalized] = now
      lastFatigueEventAtRef.current = now
      totalDeduction += FATIGUE_DEDUCTION[normalized]
      eventsRef.current.push({ type: normalized, timestamp: now })
    }

    refreshRecentEvents()

    let newScore = scoreRef.current
    let newLevel = level
    if (totalDeduction > 0) {
      newScore = clampScore(scoreRef.current - totalDeduction)
      newLevel = deriveLevel(newScore)
      scoreRef.current = newScore
      setScore(newScore)
      setLevel(newLevel)
    }

    // 冷却机制：检查是否需要触发预警
    const lastAlert = lastAlertRef.current[newLevel] || 0
    const shouldAlert = totalDeduction > 0 && newLevel >= 1 && (now - lastAlert > ALERT_COOLDOWN_MS)
    if (shouldAlert) {
      lastAlertRef.current[newLevel] = now
    }

    return { level: newLevel, score: newScore, shouldAlert }
  }, [level, refreshRecentEvents])

  // 重置状态
  const reset = useCallback(() => {
    eventsRef.current = []
    lastDeductRef.current = {}
    lastFatigueEventAtRef.current = 0
    scoreRef.current = INITIAL_SCORE
    setScore(INITIAL_SCORE)
    setLevel(0)
    setRecentEvents({ yawn: 0, drowsy: 0, headDrop: 0 })
  }, [])

  return { level, score, recentEvents, pushDetections, reset }
}
