/**
 * useVoiceAlert — 语音播报预警 Hook
 *
 * 功能：
 * - 基于 Web Speech API 的中文语音播报
 * - 冷却控制（同类别冷却期内不重复播报）
 * - 优先级打断（高优先级事件可中断正在播放的低优先级语音）
 * - 用户可调音量 / 语速 / 总开关
 * - 播报历史记录（最近 10 条）
 *
 * 已修复的问题（对照方案评审意见）：
 * - Bug #1：使用 useRef 持有 config，避免 speak 闭包捕获 stale state
 * - Bug #2：高优先级打断时调用 speechSynthesis.cancel() 中断正在播放的语音
 * - Bug #3：class_name 通过外部 alertConfig.ts 统一管理，key 与后端一致
 * - Bug #4：通过 voiceschanged 事件预加载语音列表，解决首次 getVoices() 返回空数组
 * - Bug #5：冷却时间从「开始播报」计起，删除 onend 中的重复赋值
 */

import { useRef, useCallback, useState, useEffect } from 'react'
import { ALERT_CONFIG } from '../config/alertConfig'

// 语音播报配置
export interface VoiceConfig {
  volume: number   // 0.0 ~ 1.0
  rate: number     // 0.1 ~ 10.0，推荐 0.8(慢) / 1.0(正常) / 1.2(快)
  enabled: boolean // 总开关
}

// 播报记录
export interface AlertRecord {
  time: string
  text: string
  className: string
}

export function useVoiceAlert() {
  // 冷却记录：类别 -> 上次播报时间戳
  const cooldownMapRef = useRef<Record<string, number>>({})
  // 当前正在播报的类别的优先级（0 = 无播报）
  const currentPriorityRef = useRef<number>(0)
  // 最近播报历史（最多10条）
  const [history, setHistory] = useState<AlertRecord[]>([])
  // 用户配置
  const [config, setConfig] = useState<VoiceConfig>({
    volume: 0.8,
    rate: 1.0,
    enabled: true,
  })
  // 用 ref 持有 config，让 speak 保持稳定引用（修复 Bug #1）
  const configRef = useRef(config)
  configRef.current = config

  // 预加载语音列表（修复 Bug #4）
  const voicesRef = useRef<SpeechSynthesisVoice[]>([])
  useEffect(() => {
    if (!window.speechSynthesis) return

    const loadVoices = () => {
      voicesRef.current = window.speechSynthesis.getVoices()
    }
    loadVoices()
    window.speechSynthesis.addEventListener('voiceschanged', loadVoices)
    return () => {
      window.speechSynthesis.removeEventListener('voiceschanged', loadVoices)
    }
  }, [])

  const speak = useCallback((className: string, customText?: string) => {
    const cfg = configRef.current
    if (!cfg.enabled) return
    if (!ALERT_CONFIG[className]) return
    if (!window.speechSynthesis) return

    const now = Date.now()
    const { text: defaultText, cooldown, priority, cooldownGroup, groupLabel } = ALERT_CONFIG[className]
    const text = customText || defaultText

    // 冷却检查：按 cooldownGroup 判断（同组行为共享冷却）
    // 例如 drowsy 和 yawn 都属于 'fatigue' 组，任一触发后组内全部进入冷却
    const lastTime = cooldownMapRef.current[cooldownGroup] || 0
    if (now - lastTime < cooldown * 1000) return

    // 高优先级打断：如果当前有低优先级语音正在播放，强制中断
    if (window.speechSynthesis.speaking && currentPriorityRef.current > priority) {
      window.speechSynthesis.cancel()
    }

    // 如果当前有同等或更高优先级语音正在播放，直接跳过
    if (window.speechSynthesis.speaking && currentPriorityRef.current <= priority) {
      return
    }

    // 执行播报
    const utterance = new SpeechSynthesisUtterance(text)
    utterance.lang = 'zh-CN'
    utterance.volume = cfg.volume
    utterance.rate = cfg.rate

    // 从预加载的语音列表中选择中文语音
    const voices = voicesRef.current
    const zhVoice = voices.find(v => v.lang.includes('zh')) || voices[0]
    if (zhVoice) utterance.voice = zhVoice

    // 记录当前播报优先级
    currentPriorityRef.current = priority

    utterance.onend = () => {
      currentPriorityRef.current = 0
    }
    utterance.onerror = () => {
      currentPriorityRef.current = 0
    }

    // 按 cooldownGroup 记录冷却（同组共享冷却计时器）
    cooldownMapRef.current[cooldownGroup] = now

    window.speechSynthesis.speak(utterance)

    // 更新历史记录（显示组标签而非原始 class_name）
    const timeStr = new Date().toLocaleTimeString('zh-CN', { hour12: false })
    setHistory(prev => [
      { time: timeStr, text, className: groupLabel },
      ...prev.slice(0, 9),
    ])
  }, []) // 依赖列表为空，speak 引用稳定

  const toggleEnabled = useCallback(() => {
    setConfig(prev => {
      const next = { ...prev, enabled: !prev.enabled }
      // 关闭时立即停止播报
      if (!next.enabled && window.speechSynthesis) {
        window.speechSynthesis.cancel()
        currentPriorityRef.current = 0
      }
      return next
    })
  }, [])

  const setVolume = useCallback((volume: number) => {
    setConfig(prev => ({ ...prev, volume }))
  }, [])

  const setRate = useCallback((rate: number) => {
    setConfig(prev => ({ ...prev, rate }))
  }, [])

  /** 检测浏览器是否支持 Web Speech API */
  const isSupported = typeof window !== 'undefined' && 'speechSynthesis' in window

  return { speak, config, history, toggleEnabled, setVolume, setRate, isSupported }
}
