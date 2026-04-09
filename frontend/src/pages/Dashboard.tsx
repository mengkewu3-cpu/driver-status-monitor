import { useState, useEffect, useMemo } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useAuth } from '../App'
import WelcomeScreen from '../components/dashboard/WelcomeScreen'
import BentoCard from '../components/dashboard/BentoCard'
import Dock from '../components/common/Dock'
import VideoMonitor from '../components/dashboard/VideoMonitor'
import OfflineDetect from '../components/dashboard/OfflineDetect'
import DataReport from '../components/dashboard/DataReport'
import ModelTuning from '../components/dashboard/ModelTuning'
import { LayoutDashboard, Upload, BarChart3, Settings, Image, Video, UploadCloud, Cpu, Zap, Crosshair, SlidersHorizontal, Volume2, VolumeX } from 'lucide-react'
import { ResponsiveContainer, AreaChart, Area, Tooltip as RechartsTooltip } from 'recharts'
import { statsService } from '../services/statsService'
import { modelService } from '../services/modelService'
import { clsx } from 'clsx'
import { useVoiceAlert } from '../hooks/useVoiceAlert'

type FeatureType = 'offline' | 'report' | 'tuning' | null

export default function Dashboard() {
  const { user, logout } = useAuth()
  const [hasEntered, setHasEntered] = useState(false)
  const [viewMode, setViewMode] = useState<'grid' | 'fullscreen'>('grid')
  const [activeFeature, setActiveFeature] = useState<FeatureType>(null)

  // 实时数据
  const [clock, setClock] = useState(new Date().toLocaleTimeString('zh-CN', { hour12: false }))
  const [stats, setStats] = useState<{ today: number; week: number; month: number; total: number } | null>(null)
  const [summary, setSummary] = useState<Record<string, number> | null>(null)
  const [dailyTrend, setDailyTrend] = useState<any[] | null>(null)
  const [modelLoaded, setModelLoaded] = useState<boolean | null>(null)
  const [modelDevice, setModelDevice] = useState('')
  const [modelConf, setModelConf] = useState<number | null>(null)

  // 语音播报预警
  const { speak, config: voiceConfig, history: voiceHistory, toggleEnabled, setVolume, setRate } = useVoiceAlert()

  // 实时监控状态
  const [monitorInfo, setMonitorInfo] = useState({ statusText: '等待启动', statusColor: 'bg-gray-400', animate: false, fps: 0, violations: 0, running: false })

  // 功能卡片配置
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
    modelService.getHealth().then(d => {
      setModelLoaded(d.model_loaded)
      setModelDevice(d.cuda_available ? 'GPU' : 'CPU')
    }).catch(() => {})
    modelService.getConfig().then(d => setModelConf(d.confidence ?? d.conf ?? null)).catch(() => {})
  }, [hasEntered, viewMode])

  const handleEnter = () => setHasEntered(true)
  const handleCardClick = (featureId: FeatureType) => { setActiveFeature(featureId); setViewMode('fullscreen') }
  const handleBackToGrid = () => { setViewMode('grid'); setActiveFeature(null) }
  const handleNavigate = (featureId: FeatureType) => setActiveFeature(featureId)
  const activeFeatureData = features.find(f => f.id === activeFeature)

  const pieData = useMemo(() => {
    if (!summary) return []
    const actionMap: Record<string, { label: string, color: string }> = {
      drowsy: { label: '困倦', color: '#EF4444' }, // red
      'head drop': { label: '低头', color: '#A855F7' }, // purple
      phone: { label: '手机', color: '#F97316' }, // orange
      smoking: { label: '抽烟', color: '#EAB308' }, // yellow
      distracted: { label: '分心', color: '#EC4899' }, // pink
      yawn: { label: '哈欠', color: '#F59E0B' } // amber
    }
    const total = Object.values(summary).reduce((a, b) => a + b, 0) || 1
    return Object.entries(summary)
      .filter(([_, v]) => v > 0)
      .sort((a, b) => b[1] - a[1]) // Sort descending
      .map(([k, v]) => ({
        name: actionMap[k]?.label || k,
        value: v,
        percent: Math.round((v / total) * 100),
        color: actionMap[k]?.color || '#9CA3AF'
      }))
  }, [summary])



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
            {/* 顶部用户栏 */}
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
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                        <span className="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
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



                  {/* ====== 主体网格：左侧视频 + 右侧功能卡片 ====== */}
                  <div className="grid grid-cols-5 gap-3 flex-1 min-h-0">

                    {/* 左侧：实时监控（直接嵌入，无需跳转） */}
                    <div className="col-span-3 h-full rounded-3xl bg-white/60 backdrop-blur-md flex flex-col overflow-hidden">
                      <div className="flex items-center gap-3 px-4 py-3">
                        <div className="p-2 bg-gray-900/10 rounded-xl text-gray-900">
                          <LayoutDashboard size={20} />
                        </div>
                        <h3 className="text-lg font-semibold text-gray-900">实时监控</h3>
                        
                        {/* 状态指标（最右侧） */}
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
                        </div>
                      </div>
                      <div className="flex-1 h-full px-4 pb-3">
                        <VideoMonitor onSpeak={speak} onStatusChange={setMonitorInfo} />
                      </div>
                    </div>

                    {/* 右侧：3 行纵向排列 (2/5) */}
                    <div className="col-span-2 h-full grid grid-rows-3 gap-3 min-h-0">

                      {/* 上行：离线检测 + 语音预警 并排 */}
                      <div className="grid grid-cols-2 gap-3 min-h-0 overflow-hidden">

                        {/* 离线检测（精简版） */}
                        <BentoCard
                          id="offline"
                          title="批处理中心"
                          icon={<Upload size={20} />}
                          onClick={() => handleCardClick('offline')}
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

                        {/* 语音预警卡片 */}
                        <motion.div
                          layoutId="card-voice-alert"
                          className={clsx(
                            'rounded-3xl bg-white/60 backdrop-blur-md',
                            'flex flex-col h-full overflow-hidden relative group',
                            'transition-all duration-300 hover:bg-white/80'
                          )}
                        >
                          {/* 背景装饰 */}
                          <div className="absolute top-0 right-0 w-24 h-24 bg-emerald-400/10 blur-2xl rounded-full transition-transform duration-700 group-hover:scale-150" />
                          <div className="absolute right-[-10%] bottom-[-15%] opacity-[0.03] transition-all duration-700 group-hover:scale-110 group-hover:opacity-[0.06] pointer-events-none">
                            <Volume2 size={100} />
                          </div>

                          {/* 卡片头部 */}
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

                          {/* 卡片内容 */}
                          <div className="flex-1 px-4 pb-3 relative z-10">
                            {voiceConfig.enabled ? (
                              <div className="flex flex-col h-full justify-between">
                                {/* 音量 */}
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

                                {/* 语速 + 测试 */}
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
                                    🔈 测试
                                  </button>
                                </div>

                                {/* 最近播报 */}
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
                      </div>

                      {/* 卡片 2：数据报告 */}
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

                          <div className="relative z-10 flex flex-col h-full justify-between pb-2">
                             
                             <div className="space-y-1 mt-1">
                                <p className="text-[11px] text-gray-500 font-medium">今日捕获违规行为</p>
                                <div className="flex items-baseline gap-1.5">
                                  <span className="text-4xl font-black text-gray-800 tracking-tight">
                                     {stats ? stats.today : '-'}
                                  </span>
                                  <span className="text-[10px] font-medium text-orange-600 bg-orange-100/80 px-1.5 py-0.5 rounded border border-orange-200/50">
                                    起
                                  </span>
                                </div>
                             </div>

                             <div className="flex-1 flex gap-4 w-full mt-2">
                                {/* 左侧：图例分布 */}
                                <div className="flex-1 flex flex-col justify-end min-h-[90px] border-r border-gray-100/60 pr-4 pb-1">
                                    <span className="text-[10px] uppercase tracking-wider text-gray-400 font-semibold mb-2 block">类型分布</span>
                                    {pieData.length > 0 ? (
                                       <div className="flex-1 flex flex-col justify-center gap-2 overflow-hidden w-full">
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
                                
                                {/* 右侧：趋势图 */}
                                <div className="flex-1 flex flex-col justify-end min-h-[90px] relative">
                                    <span className="text-[10px] uppercase tracking-wider text-gray-400 font-semibold mb-2 block min-h-[15px]">近 7 日违规趋势</span>
                                    
                                    <div className="flex-1 w-full min-h-[75px] flex items-end">
                                      {dailyTrend && dailyTrend.length > 0 ? (
                                        <ResponsiveContainer width="100%" height="100%">
                                          <AreaChart data={dailyTrend} margin={{ top: 5, right: 0, left: 0, bottom: 0 }}>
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

                        {/* 模型调优 */}
                        <BentoCard
                          id="tuning"
                          title="模型引擎"
                          icon={<Settings size={20} />}
                          onClick={() => handleCardClick('tuning')}
                          className="h-full relative overflow-hidden group"
                        >
                          <div className="absolute top-0 right-0 w-32 h-32 bg-indigo-400/10 blur-2xl rounded-full transition-transform duration-700 group-hover:scale-150" />
                          
                          <div className="absolute right-[-10%] bottom-[-10%] opacity-[0.03] transition-all duration-700 group-hover:-rotate-12 group-hover:scale-110 group-hover:opacity-[0.06] pointer-events-none">
                            <Cpu size={120} />
                          </div>

                          <div className="relative z-10 flex flex-col h-full justify-between pb-2">
                            
                            <div className="space-y-3 mt-1">
                               <div className="flex items-center gap-2">
                                 <div className="relative flex h-2.5 w-2.5">
                                   <span className={clsx("animate-ping absolute inline-flex h-full w-full rounded-full opacity-75", modelLoaded ? "bg-green-400" : "bg-gray-400")}></span>
                                   <span className={clsx("relative inline-flex rounded-full h-2.5 w-2.5", modelLoaded ? "bg-green-500" : "bg-gray-400")}></span>
                                 </div>
                                 <span className="text-sm font-semibold text-gray-800 truncate" title={modelLoaded ? 'YOLOv8-CBAM.pt' : '未挂载'}>
                                   {modelLoaded === null ? '读取中...' : modelLoaded ? 'YOLOv8-CBAM.pt' : '引擎未挂载'}
                                 </span>
                               </div>

                               <div className="grid grid-cols-2 gap-2">
                                 <div className="bg-gray-50/80 border border-gray-100 rounded-lg p-2 flex flex-col gap-0.5">
                                   <span className="text-[9px] text-gray-400 uppercase font-semibold">硬件挂载</span>
                                   <span className="text-xs font-bold text-indigo-600 flex items-center gap-1">
                                      <Zap size={10} /> {modelDevice || 'N/A'}
                                   </span>
                                 </div>
                                 <div className="bg-gray-50/80 border border-gray-100 rounded-lg p-2 flex flex-col gap-0.5">
                                   <span className="text-[9px] text-gray-400 uppercase font-semibold">敏感阈值</span>
                                   <span className="text-xs font-bold text-emerald-600 flex items-center gap-1">
                                      <Crosshair size={10} /> {modelConf !== null ? modelConf.toFixed(2) : '-'}
                                   </span>
                                 </div>
                               </div>
                            </div>

                            <p className="text-[9.5px] text-gray-400 mt-2 flex items-center gap-1">
                               <SlidersHorizontal size={10} /> 点击配置网络超参数与策略
                            </p>
                          </div>
                        </BentoCard>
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
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
