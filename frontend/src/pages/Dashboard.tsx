import { useState, useEffect, useMemo, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useAuth } from '../App'
import WelcomeScreen from '../components/dashboard/WelcomeScreen'
import BentoCard from '../components/dashboard/BentoCard'
import Dock from '../components/common/Dock'
import VideoMonitor, { type VideoMonitorHandle } from '../components/dashboard/VideoMonitor'
import OfflineDetect from '../components/dashboard/OfflineDetect'
import DataReport from '../components/dashboard/DataReport'
import ModelTuning from '../components/dashboard/ModelTuning'
import ModelTuningCompact from '../components/dashboard/ModelTuningCompact'
import {
  LayoutDashboard,
  Upload,
  BarChart3,
  Settings,
  X,
  Image,
  Video,
  UploadCloud,
  ShieldAlert,
  Volume2,
  VolumeX,
} from 'lucide-react'
import { ResponsiveContainer, AreaChart, Area, Tooltip as RechartsTooltip } from 'recharts'
import { statsService } from '../services/statsService'
import { clsx } from 'clsx'
import { useVoiceAlert } from '../hooks/useVoiceAlert'
import { useFatigueLevel } from '../hooks/useFatigueLevel'

type FeatureType = 'offline' | 'report' | 'tuning' | null
type ModalType = 'offline' | 'tuning' | null

export default function Dashboard() {
  const { user, logout } = useAuth()
  const [hasEntered, setHasEntered] = useState(false)
  const [viewMode, setViewMode] = useState<'grid' | 'fullscreen'>('grid')
  const [activeFeature, setActiveFeature] = useState<FeatureType>(null)
  const [activeModal, setActiveModal] = useState<ModalType>(null)

  const [clock, setClock] = useState(new Date().toLocaleTimeString('zh-CN', { hour12: false }))
  const [stats, setStats] = useState<{ today: number; week: number; month: number; total: number } | null>(null)
  const [summary, setSummary] = useState<Record<string, number> | null>(null)
  const [dailyTrend, setDailyTrend] = useState<any[] | null>(null)
  const videoMonitorRef = useRef<VideoMonitorHandle>(null)

  const { speak, config: voiceConfig, history: voiceHistory, toggleEnabled, setVolume, setRate } = useVoiceAlert()
  const { level: fatigueLevel, score: fatigueScore, recentEvents: fatigueEvents, pushDetections } = useFatigueLevel()

  const [monitorInfo, setMonitorInfo] = useState({
    statusText: '等待启动',
    statusColor: 'bg-gray-400',
    animate: false,
    fps: 0,
    violations: 0,
    running: false,
  })
  const [activeViolations, setActiveViolations] = useState<string[]>([])

  const features: { id: FeatureType; title: string; icon: typeof LayoutDashboard; component: React.ReactNode }[] = useMemo(() => [
    { id: 'offline', title: '离线检测', icon: Upload, component: <OfflineDetect /> },
    { id: 'report', title: '数据报告', icon: BarChart3, component: <DataReport /> },
    { id: 'tuning', title: '模型调优', icon: Settings, component: <ModelTuning /> },
  ], [])

  useEffect(() => {
    const timer = setInterval(() => setClock(new Date().toLocaleTimeString('zh-CN', { hour12: false })), 1000)
    return () => clearInterval(timer)
  }, [])

  useEffect(() => {
    if (!hasEntered || viewMode !== 'grid') return

    statsService.getStats().then(setStats).catch(() => {})
    statsService.getSummary().then(setSummary).catch(() => {})
    statsService.getDailyTrend(7).then(data => {
      const mapped = data.map((d: any) => ({ date: d.date.slice(5), count: d.count }))
      setDailyTrend(mapped)
    }).catch(() => {})
  }, [hasEntered, viewMode])

  const handleEnter = () => setHasEntered(true)
  const openModal = (modalType: Exclude<ModalType, null>) => setActiveModal(modalType)
  const closeModal = () => setActiveModal(null)
  const handleCardClick = (featureId: FeatureType) => {
    if (featureId === 'offline' || featureId === 'tuning') {
      openModal(featureId)
      return
    }

    setActiveFeature(featureId)
    setViewMode('fullscreen')
  }
  const handleBackToGrid = () => { setViewMode('grid'); setActiveFeature(null) }
  const handleNavigate = (featureId: FeatureType) => {
    if (featureId === 'offline' || featureId === 'tuning') {
      handleBackToGrid()
      openModal(featureId)
      return
    }

    setActiveFeature(featureId)
  }
  const handleMonitorToggle = () => {
    if (monitorInfo.running) {
      videoMonitorRef.current?.stop()
    } else {
      videoMonitorRef.current?.start()
    }
  }
  const activeFeatureData = features.find(f => f.id === activeFeature)
  const activeModalData = features.find(f => f.id === activeModal)

  useEffect(() => {
    if (!activeModal) return

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') closeModal()
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [activeModal])

  const pieData = useMemo(() => {
    if (!summary) return []
    const actionMap: Record<string, { label: string, color: string }> = {
      fatigue: { label: '疲劳', color: '#EF4444' },
      drowsy: { label: '疲劳', color: '#EF4444' },
      'head drop': { label: '低头', color: '#A855F7' },
      phone: { label: '手机', color: '#F97316' },
      smoking: { label: '抽烟', color: '#EAB308' },
      distracted: { label: '分心', color: '#EC4899' },
      drinking: { label: '喝水', color: '#06B6D4' },
      yawn: { label: '哈欠', color: '#F59E0B' },
    }
    const total = Object.values(summary).reduce((a, b) => a + b, 0) || 1
    return Object.entries(summary)
      .filter(([_, v]) => v > 0)
      .sort((a, b) => b[1] - a[1])
      .map(([k, v]) => ({
        name: actionMap[k]?.label || k,
        value: v,
        percent: Math.round((v / total) * 100),
        color: actionMap[k]?.color || '#9CA3AF'
      }))
  }, [summary])

  const fatigueLevelConfig: Record<number, { label: string; color: string; bg: string; border: string; text: string }> = {
    0: { label: '清醒', color: '#22C55E', bg: 'rgba(34,197,94,0.08)', border: 'rgba(34,197,94,0.22)', text: '状态良好' },
    1: { label: '轻度疲劳', color: '#EAB308', bg: 'rgba(234,179,8,0.10)', border: 'rgba(234,179,8,0.26)', text: '请注意休息' },
    2: { label: '中度疲劳', color: '#F97316', bg: 'rgba(249,115,22,0.10)', border: 'rgba(249,115,22,0.28)', text: '建议立即休息' },
    3: { label: '严重疲劳', color: '#EF4444', bg: 'rgba(239,68,68,0.10)', border: 'rgba(239,68,68,0.30)', text: '危险，请立即停车' },
  }
  const currentFatigue = fatigueLevelConfig[fatigueLevel]
  const violationLabelMap: Record<string, string> = {
    fatigue: '疲劳',
    drowsy: '疲劳',
    yawn: '哈欠',
    phone: '打电话',
    smoking: '抽烟',
    distracted: '分心',
    drinking: '喝水',
    'head drop': '低头',
    head_drop: '低头',
  }
  const activeViolationLabels = Array.from(new Set(activeViolations.map(v => violationLabelMap[v] || v)))
  const hasActiveDanger = activeViolationLabels.length > 0

  return (
    <div className="min-h-screen bg-[#F5F5F7]">
      <AnimatePresence mode="wait">
        {!hasEntered ? (
          <WelcomeScreen key="welcome" onEnter={handleEnter} />
        ) : (
          <motion.div
            key="dashboard"
            className="h-screen p-3 lg:p-4 flex flex-col overflow-hidden"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.4 }}
          >
            <AnimatePresence>
              {viewMode === 'grid' && (
                <motion.div
                  initial={{ opacity: 0, y: -20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  className="flex items-center justify-between mb-2"
                >
                  <h1 className="text-2xl font-bold text-gray-900">Driver Status</h1>
                  <div className="flex items-center gap-4">
                    <div className="hidden md:flex items-center gap-2 px-3 py-1.5 bg-white/60 backdrop-blur-sm rounded-full border border-gray-200/50">
                      <span className="relative flex h-2 w-2">
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75" />
                        <span className="relative inline-flex rounded-full h-2 w-2 bg-green-500" />
                      </span>
                      <span className="text-xs text-gray-500">系统运行中</span>
                      <span className="text-xs text-gray-400 font-mono">{clock}</span>
                    </div>
                    <span className="text-sm text-gray-500">{user?.username}</span>
                    <button onClick={logout} className="text-sm text-gray-400 hover:text-red-500 transition-colors">退出</button>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>

            <div className="flex-1 flex flex-col min-h-0">
              <AnimatePresence mode="wait">
                {viewMode === 'grid' ? (
                  <motion.div key="grid" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="flex-1 flex flex-col min-h-0">
                    <div className="grid grid-cols-5 gap-3 flex-1 min-h-0">
                      <div className="col-span-3 h-full rounded-3xl bg-white/60 backdrop-blur-md flex flex-col overflow-hidden">
                        <div className="flex items-center gap-3 px-4 py-3">
                          <div className="p-2 bg-gray-900/10 rounded-xl text-gray-900">
                            <LayoutDashboard size={20} />
                          </div>
                          <h3 className="text-lg font-semibold text-gray-900">实时监控</h3>

                          <div className="ml-auto flex items-center gap-2">
                            <div className="flex items-center gap-2 px-2.5 py-1 bg-gray-100/80 rounded-lg">
                              <div className={clsx('w-2 h-2 rounded-full', monitorInfo.statusColor, monitorInfo.animate && 'animate-pulse')} />
                              <span className="text-[11px] font-medium text-gray-600">{monitorInfo.statusText}</span>
                            </div>
                            <div className="flex items-center gap-2.5 px-2.5 py-1 bg-gray-100/80 rounded-lg">
                              <span className="text-[11px] text-gray-500">FPS <span className="font-semibold text-gray-800">{monitorInfo.fps}</span></span>
                              <span className="w-px h-3 bg-gray-200" />
                              <span className="text-[11px] text-gray-500">违规 <span className="font-semibold text-red-500">{monitorInfo.violations}</span></span>
                            </div>
                            <button
                              onClick={handleMonitorToggle}
                              className="px-3 py-1 rounded-lg bg-red-500 hover:bg-red-600 text-white text-[11px] font-semibold shadow-sm shadow-red-500/20 transition-colors"
                            >
                              {monitorInfo.running ? '停止监控' : '启动监控'}
                            </button>
                          </div>
                        </div>
                        <div className="flex-1 h-full px-4 pb-3 min-h-0 grid grid-rows-[2.13fr_0.72fr] gap-3">
                          <div className="min-h-0">
                            <VideoMonitor
                              ref={videoMonitorRef}
                              hideInlineControls
                              onSpeak={speak}
                              onStatusChange={setMonitorInfo}
                              onDetections={pushDetections}
                              onActiveViolationsChange={setActiveViolations}
                            />
                          </div>

                          <div className="grid grid-cols-[2fr_1fr] gap-3 min-h-0">
                            <motion.div
                              className={clsx(
                                'relative overflow-hidden rounded-2xl border backdrop-blur-sm flex items-center',
                                hasActiveDanger
                                  ? 'bg-red-50/70 border-red-200/70'
                                  : 'bg-white/50 border-gray-200/50'
                              )}
                              animate={{
                                boxShadow: hasActiveDanger ? '0 12px 28px rgba(239,68,68,0.16)' : '0 0 0 rgba(0,0,0,0)',
                              }}
                              transition={{ duration: 0.25 }}
                            >
                              {(['left', 'right'] as const).map((side) => (
                                <motion.div
                                  key={side}
                                  className={clsx(
                                    'absolute top-5 bottom-5 w-4 rounded-full border',
                                    side === 'left' ? 'left-5' : 'right-5',
                                    hasActiveDanger
                                      ? 'border-red-300 bg-red-500'
                                      : 'border-gray-200 bg-gray-100'
                                  )}
                                  animate={hasActiveDanger ? {
                                    opacity: [0.35, 1, 0.35],
                                    boxShadow: [
                                      '0 0 0 rgba(239,68,68,0)',
                                      '0 0 22px rgba(239,68,68,0.7)',
                                      '0 0 0 rgba(239,68,68,0)',
                                    ],
                                  } : {
                                    opacity: 1,
                                    boxShadow: '0 0 0 rgba(0,0,0,0)',
                                  }}
                                  transition={hasActiveDanger ? { repeat: Infinity, duration: 0.75 } : { duration: 0.2 }}
                                />
                              ))}

                              <div className="w-full px-10 text-center relative z-10">
                                <p className={clsx(
                                  'text-[11px] font-semibold tracking-wide mb-1',
                                  hasActiveDanger ? 'text-red-500' : 'text-gray-400'
                                )}>
                                  实时监测状态栏
                                </p>
                                <p className={clsx(
                                  'text-sm font-bold truncate',
                                  hasActiveDanger ? 'text-red-600' : 'text-gray-800'
                                )}>
                                  {hasActiveDanger
                                    ? `检测到 ${activeViolationLabels.join('、')} 危险行为`
                                    : '当前状态安全'}
                                </p>
                                <p className="text-[10px] text-gray-400 mt-1 truncate">
                                  {hasActiveDanger ? '请立即纠正驾驶行为' : '未检测到危险驾驶行为'}
                                </p>
                              </div>
                            </motion.div>

                            <ModelTuningCompact onClick={() => openModal('tuning')} />
                          </div>
                        </div>
                      </div>

                      <div className="col-span-2 h-full grid grid-rows-[1.35fr_0.78fr_0.72fr] gap-3 min-h-0">
                        <BentoCard
                          id="report"
                          title="数据透视"
                          icon={<BarChart3 size={20} />}
                          onClick={() => handleCardClick('report')}
                          className="h-full relative overflow-hidden group"
                        >
                          <div className="absolute top-0 right-0 w-32 h-32 bg-orange-400/10 blur-2xl rounded-full transition-transform duration-700 group-hover:scale-150" />
                          <div className="absolute right-[-10%] bottom-[-10%] opacity-[0.03] transition-all duration-700 group-hover:scale-110 group-hover:opacity-[0.06] pointer-events-none">
                            <BarChart3 size={120} />
                          </div>

                          <div className="relative z-10 flex flex-col h-full min-h-0 gap-2 pb-1">
                            <div className="shrink-0 flex items-center justify-between gap-3 mt-0">
                              <div>
                                <p className="text-[11px] text-gray-500 font-medium">今日捕获违规行为</p>
                                <div className="flex items-baseline gap-1.5">
                                  <span className="text-3xl font-black text-gray-800 tracking-tight leading-none">
                                    {stats ? stats.today : '-'}
                                  </span>
                                  <span className="text-[10px] font-medium text-orange-600 bg-orange-100/80 px-1.5 py-0.5 rounded border border-orange-200/50">
                                    起
                                  </span>
                                </div>
                              </div>
                            </div>

                            <div className="flex-1 min-h-0 grid grid-cols-2 gap-3 w-full">
                              <div className="min-w-0 min-h-0 flex flex-col border-r border-gray-100/60 pr-3 pb-1">
                                <span className="shrink-0 text-[10px] uppercase tracking-wider text-gray-400 font-semibold mb-1 block">类型分布</span>
                                {pieData.length > 0 ? (
                                  <div className="flex-1 min-h-0 flex flex-col justify-center gap-1.5 overflow-hidden w-full">
                                    {pieData.slice(0, 4).map((entry, index) => (
                                      <div key={index} className="flex items-center justify-between text-xs w-full">
                                        <div className="flex items-center gap-1.5 truncate">
                                          <span className="w-2.5 h-2.5 rounded flex-shrink-0" style={{ backgroundColor: entry.color }} />
                                          <span className="text-[10.5px] text-gray-600 truncate font-medium tracking-wide">{entry.name}</span>
                                        </div>
                                        <div className="flex items-center gap-2 flex-shrink-0 text-[10px]">
                                          <span className="text-gray-400 font-mono inline-block w-6 text-right">{entry.percent}%</span>
                                          <span className="font-bold text-gray-800 font-mono inline-block w-4 text-right">{entry.value}</span>
                                        </div>
                                      </div>
                                    ))}
                                  </div>
                                ) : (
                                  <div className="w-full h-full flex items-center justify-center">
                                    <span className="text-[10px] text-gray-400">暂无数据</span>
                                  </div>
                                )}
                              </div>

                              <div className="min-w-0 min-h-0 flex flex-col relative">
                                <span className="shrink-0 text-[10px] uppercase tracking-wider text-gray-400 font-semibold mb-1 block">近 7 日违规趋势</span>
                                <div className="flex-1 min-h-0 w-full">
                                  {dailyTrend && dailyTrend.length > 0 ? (
                                    <ResponsiveContainer width="100%" height="100%">
                                      <AreaChart data={dailyTrend} margin={{ top: 8, right: 2, left: 0, bottom: 2 }}>
                                        <defs>
                                          <linearGradient id="colorCount" x1="0" y1="0" x2="0" y2="1">
                                            <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.15}/>
                                            <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                                          </linearGradient>
                                        </defs>
                                        <RechartsTooltip
                                          contentStyle={{ fontSize: '10px', padding: '4px 8px', borderRadius: '6px', border: '1px solid #e5e7eb', boxShadow: '0 4px 12px rgba(0,0,0,0.05)' }}
                                          itemStyle={{ color: '#3b82f6', fontWeight: 600 }}
                                          labelStyle={{ color: '#9ca3af', marginBottom: '2px', fontWeight: 500 }}
                                          cursor={{ stroke: '#9ca3af', strokeWidth: 1, strokeDasharray: '3 3' }}
                                        />
                                        <Area type="monotone" dataKey="count" name="违规数" stroke="#3b82f6" strokeWidth={2.5} fillOpacity={1} fill="url(#colorCount)" isAnimationActive={true} />
                                      </AreaChart>
                                    </ResponsiveContainer>
                                  ) : (
                                    <div className="w-full h-full flex items-center justify-center border border-dashed border-gray-100 rounded-lg">
                                      <span className="text-[10px] text-gray-400">加载中...</span>
                                    </div>
                                  )}
                                </div>
                              </div>
                            </div>

                            <div className="flex items-center justify-between pt-2">
                              <div className="flex items-center gap-1.5">
                                <span className="text-[9px] text-gray-500 bg-gray-100/80 border border-gray-200/50 px-1.5 py-0.5 rounded">多维分析</span>
                                <span className="text-[9px] text-gray-500 bg-gray-100/80 border border-gray-200/50 px-1.5 py-0.5 rounded">CSV 导出</span>
                              </div>
                              <span className="text-[9px] text-gray-400 hover:text-orange-500 transition-colors cursor-pointer">查看全部 &rarr;</span>
                            </div>
                          </div>
                        </BentoCard>

                        <motion.div
                          layoutId="card-fatigue-alert"
                          className={clsx(
                            'rounded-3xl bg-white/60 backdrop-blur-md border',
                            'flex flex-col h-full overflow-hidden relative group',
                            'transition-all duration-300 hover:bg-white/80'
                          )}
                          animate={{
                            borderColor: currentFatigue.border,
                            boxShadow: `0 14px 34px ${currentFatigue.color}14`,
                          }}
                          transition={{ duration: 0.35 }}
                        >
                          <div
                            className="absolute top-0 right-0 w-32 h-32 blur-2xl rounded-full transition-transform duration-700 group-hover:scale-150"
                            style={{ backgroundColor: `${currentFatigue.color}18` }}
                          />
                          <div className="absolute right-[-8%] bottom-[-20%] opacity-[0.04] transition-all duration-700 group-hover:scale-110 pointer-events-none">
                            <ShieldAlert size={120} />
                          </div>

                          <div className="flex items-center gap-2.5 p-4 pb-2">
                            <motion.div
                              className="p-2 rounded-xl"
                              animate={{
                                backgroundColor: currentFatigue.bg,
                                color: currentFatigue.color,
                              }}
                              transition={{ duration: 0.35 }}
                            >
                              <ShieldAlert size={18} />
                            </motion.div>
                            <h3 className="text-base font-semibold text-gray-900">疲劳递进预警</h3>
                          </div>

                          <div className="relative z-10 flex-1 min-h-0 px-4 pb-3">
                            <div className="h-full grid grid-cols-[1fr_96px] gap-4 items-center">
                              <div className="min-w-0 flex flex-col justify-center gap-3">
                                <div className="flex gap-1.5">
                                  {([0, 1, 2, 3] as const).map((level) => (
                                    <motion.div
                                      key={level}
                                      className="h-2.5 flex-1 rounded-full"
                                      animate={{
                                        backgroundColor: level <= fatigueLevel ? fatigueLevelConfig[level].color : 'rgba(0,0,0,0.08)',
                                        scale: level === fatigueLevel ? [1, 1.12, 1] : 1,
                                      }}
                                      transition={
                                        level === fatigueLevel
                                          ? { repeat: Infinity, duration: 1.5 }
                                          : { duration: 0.2 }
                                      }
                                    />
                                  ))}
                                </div>

                                <div>
                                  <p className="text-sm font-bold" style={{ color: currentFatigue.color }}>
                                    L{fatigueLevel} · {currentFatigue.label}
                                  </p>
                                  <p className="text-[11px] text-gray-400 mt-0.5 transition-colors duration-300">
                                    {currentFatigue.text} · 状态分 {fatigueScore}/100
                                  </p>
                                </div>

                                <div className="flex flex-wrap gap-1.5 text-[10px] text-gray-500">
                                  <span className="px-2 py-0.5 rounded-md bg-gray-100/80 border border-gray-200/50">哈欠 ×{fatigueEvents.yawn}</span>
                                  <span className="px-2 py-0.5 rounded-md bg-gray-100/80 border border-gray-200/50">疲劳 ×{fatigueEvents.drowsy}</span>
                                  <span className="px-2 py-0.5 rounded-md bg-gray-100/80 border border-gray-200/50">低头 ×{fatigueEvents.headDrop}</span>
                                </div>
                              </div>

                              <motion.div
                                className="h-[88px] rounded-2xl border flex flex-col items-center justify-center shadow-sm"
                                animate={{
                                  backgroundColor: currentFatigue.bg,
                                  borderColor: currentFatigue.border,
                                }}
                                transition={{ duration: 0.35 }}
                              >
                                <span className="text-[10px] text-gray-400 font-semibold tracking-wide leading-none mb-1">疲劳分</span>
                                <span className="text-5xl font-black tracking-tight leading-none" style={{ color: currentFatigue.color }}>
                                  {fatigueScore}
                                </span>
                              </motion.div>
                            </div>
                          </div>
                        </motion.div>

                        <div className="grid grid-cols-2 gap-3 min-h-0 overflow-hidden">
                          <motion.div
                            layoutId="card-voice-alert"
                            className={clsx(
                              'rounded-3xl bg-white/60 backdrop-blur-md',
                              'flex flex-col h-full overflow-hidden relative group',
                              'transition-all duration-300 hover:bg-white/80'
                            )}
                          >
                            <div className="absolute top-0 right-0 w-24 h-24 bg-emerald-400/10 blur-2xl rounded-full transition-transform duration-700 group-hover:scale-150" />
                            <div className="absolute right-[-10%] bottom-[-15%] opacity-[0.03] transition-all duration-700 group-hover:scale-110 group-hover:opacity-[0.06] pointer-events-none">
                              <Volume2 size={100} />
                            </div>

                            <div className="flex items-center justify-between p-4 pb-2">
                              <div className="flex items-center gap-2.5">
                                <div className="p-2 bg-gray-900/10 rounded-xl text-gray-900">
                                  {voiceConfig.enabled ? <Volume2 size={18} /> : <VolumeX size={18} />}
                                </div>
                                <h3 className="text-base font-semibold text-gray-900">语音预警</h3>
                              </div>
                              <button
                                onClick={toggleEnabled}
                                className={clsx(
                                  'relative w-9 h-[18px] rounded-full transition-colors duration-200 flex-shrink-0',
                                  voiceConfig.enabled ? 'bg-green-500' : 'bg-gray-300'
                                )}
                              >
                                <span className={clsx(
                                  'absolute left-[2px] top-[2px] w-[14px] h-[14px] rounded-full bg-white shadow-sm transition-transform duration-200',
                                  voiceConfig.enabled ? 'translate-x-[16px]' : 'translate-x-0'
                                )} />
                              </button>
                            </div>

                            <div className="flex-1 px-4 pb-3 relative z-10">
                              {voiceConfig.enabled ? (
                                <div className="flex flex-col h-full justify-between">
                                  <div className="flex items-center gap-2">
                                    <span className="text-[10px] text-gray-400 w-6">音量</span>
                                    <input
                                      type="range" min="0" max="1" step="0.1"
                                      value={voiceConfig.volume}
                                      onChange={e => setVolume(parseFloat(e.target.value))}
                                      className="flex-1 h-1 accent-gray-700"
                                    />
                                    <span className="text-[10px] text-gray-400 w-7 text-right">{Math.round(voiceConfig.volume * 100)}%</span>
                                  </div>

                                  <div className="flex items-center justify-between mt-2">
                                    <div className="flex items-center gap-1">
                                      <span className="text-[10px] text-gray-400 mr-0.5">语速</span>
                                      {[
                                        { label: '慢', value: 0.8 },
                                        { label: '正常', value: 1.0 },
                                        { label: '快', value: 1.2 },
                                      ].map(opt => (
                                        <button
                                          key={opt.value}
                                          onClick={() => setRate(opt.value)}
                                          className={clsx(
                                            'px-1.5 py-0.5 rounded text-[10px] transition-colors',
                                            voiceConfig.rate === opt.value
                                              ? 'bg-gray-900 text-white'
                                              : 'bg-gray-100 text-gray-500 hover:bg-gray-200'
                                          )}
                                        >
                                          {opt.label}
                                        </button>
                                      ))}
                                    </div>
                                    <button
                                      onClick={() => speak('drowsy')}
                                      className="px-2 py-0.5 text-[10px] text-gray-500 hover:text-gray-700 bg-white/70 hover:bg-white rounded-md border border-gray-200/50 transition-colors"
                                    >
                                      测试
                                    </button>
                                  </div>

                                  <div className="mt-2 flex-1 min-h-0">
                                    <span className="text-[9px] text-gray-400 uppercase tracking-wider">最近播报</span>
                                    {voiceHistory.length > 0 ? (
                                      <div className="mt-1 space-y-0.5 overflow-y-auto max-h-[3.5rem]">
                                        {voiceHistory.slice(0, 3).map((record, i) => (
                                          <div key={i} className="flex items-center gap-1.5 text-[10px] text-gray-500">
                                            <span className="text-gray-400 font-mono text-[9px]">{record.time}</span>
                                            <span className="truncate">{record.text}</span>
                                          </div>
                                        ))}
                                      </div>
                                    ) : (
                                      <p className="text-[10px] text-gray-300 mt-1">暂无播报记录</p>
                                    )}
                                  </div>
                                </div>
                              ) : (
                                <div className="flex flex-col items-center justify-center h-full gap-2 text-gray-400">
                                  <VolumeX size={28} className="opacity-30" />
                                  <p className="text-xs">语音预警已关闭</p>
                                  <p className="text-[10px] text-gray-300">开启后自动播报违规预警</p>
                                </div>
                              )}
                            </div>
                          </motion.div>

                          <BentoCard
                            id="offline"
                            title="批处理中心"
                            icon={<Upload size={20} />}
                            onClick={() => openModal('offline')}
                            className="h-full relative overflow-hidden group"
                          >
                            <div className="absolute inset-0 opacity-[0.03] transition-opacity duration-500 group-hover:opacity-[0.08]" style={{
                              backgroundImage: 'radial-gradient(circle at 2px 2px, black 1px, transparent 0)',
                              backgroundSize: '24px 24px'
                            }} />
                            <div className="absolute right-[-15%] bottom-[-25%] opacity-[0.03] transition-all duration-700 group-hover:scale-110 group-hover:opacity-[0.06] pointer-events-none">
                              <UploadCloud size={120} />
                            </div>

                            <div className="flex flex-col items-center justify-center h-full gap-2 w-full relative z-10">
                              <div className="w-full flex-1 border-2 border-dashed border-gray-200/80 rounded-xl flex flex-col items-center justify-center gap-2 transition-all duration-300 bg-white/40 group-hover:border-blue-400/50 group-hover:bg-blue-50/30">
                                <motion.div
                                  animate={{ y: [0, -3, 0] }}
                                  transition={{ repeat: Infinity, duration: 3, ease: "easeInOut" }}
                                  className="relative"
                                >
                                  <div className="absolute inset-0 bg-blue-400 blur-xl opacity-20 rounded-full" />
                                  <div className="p-2.5 bg-white rounded-full shadow-sm border border-gray-100 relative">
                                    <UploadCloud size={20} className="text-blue-500" />
                                  </div>
                                </motion.div>
                                <p className="text-xs font-semibold text-gray-700">拖拽上传</p>
                                <div className="flex items-center gap-1.5">
                                  <span className="flex items-center gap-1 px-2 py-0.5 bg-white/90 rounded border border-gray-100 text-[10px] text-gray-600 shadow-sm">
                                    <Image size={10} className="text-blue-500" />图片
                                  </span>
                                  <span className="flex items-center gap-1 px-2 py-0.5 bg-white/90 rounded border border-gray-100 text-[10px] text-gray-600 shadow-sm">
                                    <Video size={10} className="text-purple-500" />视频
                                  </span>
                                </div>
                              </div>
                            </div>
                          </BentoCard>
                        </div>
                      </div>
                    </div>
                  </motion.div>
                ) : (
                  <motion.div
                    key="fullscreen"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    className="fixed inset-0 bg-[#F5F5F7] z-40"
                  >
                    {activeFeatureData && (
                      <BentoCard
                        id={activeFeatureData.id!}
                        title={activeFeatureData.title}
                        icon={<activeFeatureData.icon size={20} />}
                        isFullScreen
                      >
                        {activeFeatureData.component}
                      </BentoCard>
                    )}
                    <Dock
                      activeFeature={activeFeature}
                      onNavigate={handleNavigate}
                      onBack={handleBackToGrid}
                    />
                  </motion.div>
                )}
              </AnimatePresence>
            </div>

            <AnimatePresence>
              {activeModalData && (
                <motion.div
                  className="fixed inset-0 z-50 bg-black/20 backdrop-blur-md flex items-center justify-center p-4"
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0 }}
                  onClick={closeModal}
                >
                  <motion.div
                    className="w-[920px] h-[720px] max-w-[92vw] max-h-[86vh] rounded-3xl bg-white border border-white/60 shadow-2xl overflow-hidden flex flex-col"
                    initial={{ opacity: 0, scale: 0.96, y: 18 }}
                    animate={{ opacity: 1, scale: 1, y: 0 }}
                    exit={{ opacity: 0, scale: 0.96, y: 18 }}
                    transition={{ duration: 0.22, ease: 'easeOut' }}
                    onClick={(event) => event.stopPropagation()}
                  >
                    <div className="flex items-center justify-between gap-3 px-5 py-4 border-b border-gray-200/60 flex-shrink-0">
                      <div className="flex items-center gap-3 min-w-0">
                        <div className="p-2 bg-gray-900/10 rounded-xl text-gray-900">
                          <activeModalData.icon size={20} />
                        </div>
                        <h2 className="text-lg font-semibold text-gray-900 truncate">{activeModalData.title}</h2>
                      </div>
                      <button
                        onClick={closeModal}
                        className="p-2 rounded-xl text-gray-400 hover:text-gray-900 hover:bg-gray-100/80 transition-colors"
                        aria-label="关闭弹窗"
                      >
                        <X size={18} />
                      </button>
                    </div>

                    <div className="flex-1 min-h-0 overflow-y-auto overflow-x-hidden px-5 pb-6">
                      {activeModalData.component}
                    </div>
                  </motion.div>
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
