import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import Button from '../common/Button'
import { Download, AlertTriangle, Phone, Cigarette, Clock, Camera, Upload } from 'lucide-react'
import { clsx } from 'clsx'
import { statsService } from '../../services/statsService'
import {
  ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid,
  PieChart, Pie, Cell, BarChart, Bar, Treemap
} from 'recharts'

interface Violation {
  id: number
  timestamp: string
  action: string
  image_path?: string
  confidence?: number
  source?: string
}

const actionLabels: Record<string, { label: string; icon: typeof AlertTriangle; color: string }> = {
  drowsy: { label: '疲劳驾驶', icon: Clock, color: 'bg-yellow-50 text-yellow-600' },
  yawn: { label: '打哈欠', icon: Clock, color: 'bg-yellow-50 text-yellow-600' },
  phone: { label: '打电话', icon: Phone, color: 'bg-red-50 text-red-600' },
  smoking: { label: '吸烟', icon: Cigarette, color: 'bg-orange-50 text-orange-600' },
  'head drop': { label: '低头', icon: AlertTriangle, color: 'bg-purple-50 text-purple-600' },
  distracted: { label: '分心驾驶', icon: AlertTriangle, color: 'bg-pink-50 text-pink-600' },
}

const PIE_COLORS: Record<string, string> = {
  drowsy: '#eab308', yawn: '#f59e0b', phone: '#ef4444',
  smoking: '#f97316', 'head drop': '#a855f7', distracted: '#ec4899',
}
const FALLBACK_COLORS = ['#6366f1', '#14b8a6', '#f43f5e', '#8b5cf6', '#0ea5e9', '#f97316']

// 违规画廊
function ViolationGallery({ violations, emptyText, onSelect }: {
  violations: Violation[]; emptyText: string; onSelect: (v: Violation) => void
}) {
  return (
    <div className="grid grid-cols-4 gap-2">
      {violations.length === 0 ? (
        <p className="text-gray-400 text-xs col-span-4 text-center py-6">{emptyText}</p>
      ) : violations.map((v) => {
        const info = actionLabels[v.action] || actionLabels.drowsy
        const Icon = info.icon
        return (
          <motion.div key={v.id} whileHover={{ scale: 1.05 }}
            className="group relative aspect-square bg-gray-100 rounded-xl overflow-hidden cursor-pointer shadow-sm"
            onClick={() => onSelect(v)}>
            {v.image_path ? (
              <img src={`http://localhost:8000/violation_records/${v.image_path.split(/[\/\\]/).pop()}`}
                className="w-full h-full object-cover" alt="violation" />
            ) : (
              <div className="absolute inset-0 flex items-center justify-center bg-gray-200">
                <Icon className="w-4 h-4 text-gray-400" />
              </div>
            )}
            <div className={clsx('absolute bottom-1 left-1 right-1 text-[8px] text-center py-0.5 rounded-md backdrop-blur-md bg-white/70 font-semibold', info.color)}>
              {actionLabels[v.action]?.label || v.action} · {v.timestamp.split('T')[1]?.substring(0, 5) || v.timestamp}
            </div>
          </motion.div>
        )
      })}
    </div>
  )
}

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-white/90 backdrop-blur-sm border border-gray-200 rounded-xl px-3 py-2 shadow-lg">
      <p className="text-xs text-gray-500 mb-0.5">{label}</p>
      <p className="text-sm font-semibold text-gray-800">{payload[0].value} 次违规</p>
    </div>
  )
}

export default function DataReport() {
  const [selectedViolation, setSelectedViolation] = useState<Violation | null>(null)
  const [stats, setStats] = useState<{ today: number; week: number; month: number; total: number } | null>(null)
  const [streamViolations, setStreamViolations] = useState<Violation[]>([])
  const [offlineViolations, setOfflineViolations] = useState<Violation[]>([])
  const [dailyTrend, setDailyTrend] = useState<{ date: string; count: number }[]>([])
  const [typeSummary, setTypeSummary] = useState<{ name: string; value: number; key: string }[]>([])

  const exportCSV = () => { window.open('http://localhost:8000/api/stats/export') }

  useEffect(() => {
    statsService.getStats().then(setStats).catch(console.error)
    statsService.getDailyTrend(7).then(setDailyTrend).catch(console.error)
    statsService.getSummary().then(data => {
      const fullSummary = Object.keys(actionLabels).map(key => ({
        name: actionLabels[key].label,
        value: (data[key] as number) || 0,
        key
      }))
      // 按 value 排序
      fullSummary.sort((a, b) => b.value - a.value)
      setTypeSummary(fullSummary)
    }).catch(console.error)
    statsService.getViolations(12, undefined, 'stream').then(d => setStreamViolations(d.records)).catch(console.error)
    statsService.getViolations(12, undefined, 'offline').then(d => setOfflineViolations(d.records)).catch(console.error)
  }, [])

  const chartData = dailyTrend.map(d => ({ ...d, label: d.date.slice(5) }))
  const kpiCards = stats ? [
    { label: '今日', value: stats.today, color: 'text-red-500', border: 'border-l-red-400' },
    { label: '本周', value: stats.week, color: 'text-orange-500', border: 'border-l-orange-400' },
    { label: '本月', value: stats.month, color: 'text-blue-500', border: 'border-l-blue-400' },
    { label: '总计', value: stats.total, color: 'text-gray-700', border: 'border-l-gray-400' },
  ] : []
  const typeTotal = typeSummary.reduce((s, t) => s + t.value, 0)

  // Treemap 数据：保底最小面积（总量的10%），确保所有板块可读
  const treemapData = typeSummary.map(d => ({
    ...d,
    renderSize: Math.max(d.value, typeTotal * 0.10, 1)
  }))


  return (
    <div className="w-full h-full">
      <div className="flex gap-8 h-full max-w-7xl mx-auto">

        {/* ===== 左侧：抓拍画廊 ===== */}
        <div className="w-[35%] flex flex-col gap-5 pr-2">
          <div>
            <div className="flex items-center gap-2 mb-3">
              <Camera className="w-3.5 h-3.5 text-green-500" />
              <p className="text-xs text-gray-500 font-medium">实时监控抓拍</p>
              <span className="text-[10px] text-gray-400 bg-gray-100 px-1.5 py-0.5 rounded-full">{streamViolations.length} 条</span>
            </div>
            <ViolationGallery violations={streamViolations} emptyText="暂无实时监控违规记录" onSelect={setSelectedViolation} />
          </div>
          <div>
            <div className="flex items-center gap-2 mb-3">
              <Upload className="w-3.5 h-3.5 text-blue-500" />
              <p className="text-xs text-gray-500 font-medium">离线检测抓拍</p>
              <span className="text-[10px] text-gray-400 bg-gray-100 px-1.5 py-0.5 rounded-full">{offlineViolations.length} 条</span>
            </div>
            <ViolationGallery violations={offlineViolations} emptyText="暂无离线检测违规记录" onSelect={setSelectedViolation} />
          </div>
        </div>

        {/* ===== 右侧：图表与分析 ===== */}
        <div className="flex-1 flex flex-col gap-4 pl-2">

          {/* 标题 + 导出 */}
          <div className="flex items-center justify-between">
            <p className="text-gray-500 text-sm font-medium">数据分析</p>
            <Button variant="ghost" size="sm" onClick={exportCSV}>
              <Download className="w-4 h-4 mr-1" />导出 CSV
            </Button>
          </div>

          {/* KPI x4 */}
          <div className="grid grid-cols-4 gap-2.5">
            {kpiCards.map((card, i) => (
              <motion.div key={card.label} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.05 }}
                className={clsx('p-3 bg-white rounded-xl shadow-sm border-l-[3px]', card.border)}>
                <p className="text-[10px] text-gray-400 mb-0.5">{card.label}</p>
                <span className={clsx('text-xl font-bold', card.color)}>{card.value}</span>
              </motion.div>
            ))}
          </div>

          {/* 第二行：折线图 + 环形图 并排 */}
          <div className="grid grid-cols-5 gap-4">
            {/* 折线图 (3列) */}
            <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.15 }}
              className="col-span-3 bg-white rounded-2xl shadow-sm p-4">
              <p className="text-xs text-gray-400 mb-3">近 7 日违规趋势</p>
              <div className="h-44">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={chartData} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
                    <defs>
                      <linearGradient id="colorCount" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                        <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                    <XAxis dataKey="label" tick={{ fontSize: 11, fill: '#9ca3af' }} axisLine={false} tickLine={false} />
                    <YAxis tick={{ fontSize: 11, fill: '#9ca3af' }} axisLine={false} tickLine={false} allowDecimals={false} />
                    <Tooltip content={<CustomTooltip />} />
                    <Area type="monotone" dataKey="count" stroke="#3b82f6" strokeWidth={2.5}
                      fill="url(#colorCount)" dot={{ r: 3, fill: '#3b82f6', strokeWidth: 0 }}
                      activeDot={{ r: 5, fill: '#2563eb' }} animationDuration={800} />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </motion.div>

            {/* 环形图 (2列) */}
            <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.25 }}
              className="col-span-2 bg-white rounded-2xl shadow-sm p-4 flex flex-col">
              <p className="text-xs text-gray-400 mb-1">类型分布</p>
              {typeSummary.length === 0 ? (
                <div className="flex-1 flex items-center justify-center"><p className="text-xs text-gray-300">暂无数据</p></div>
              ) : (
                <div className="flex-1 relative">
                  <ResponsiveContainer width="100%" height={170}>
                    <PieChart>
                      <Pie data={typeSummary} cx="50%" cy="50%" innerRadius={38} outerRadius={62}
                        paddingAngle={3} dataKey="value" animationDuration={800}>
                        {typeSummary.map((entry, i) => (
                          <Cell key={entry.name} fill={PIE_COLORS[entry.key] || FALLBACK_COLORS[i % FALLBACK_COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip formatter={(value: any, name: any) => [`${value} 次`, name]}
                        contentStyle={{ borderRadius: 12, fontSize: 12, border: '1px solid #e5e7eb' }} />
                    </PieChart>
                  </ResponsiveContainer>
                  <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                    <div className="text-center">
                      <span className="text-lg font-bold text-gray-800">{typeTotal}</span>
                      <p className="text-[9px] text-gray-400">总计</p>
                    </div>
                  </div>
                </div>
              )}
            </motion.div>
          </div>

          {/* 第三行：板块热力图 + 横向柱状图 并排 */}
          <div className="grid grid-cols-5 gap-4">

            {/* 违规行为热力图 (Treemap) (2列) */}
            <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.35 }}
              className="col-span-2 bg-white rounded-2xl shadow-sm p-4 flex flex-col relative overflow-hidden">
              <div className="flex items-center justify-between mb-3">
                <p className="text-xs text-gray-400">违规行为热力图</p>
              </div>

              <div className="flex-1 flex flex-col justify-center min-h-[260px]">
                {typeSummary.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <Treemap
                      data={treemapData}
                      dataKey="renderSize"
                      aspectRatio={1}
                      stroke="#fff"
                      isAnimationActive={false}
                      content={(props: any) => {
                        const { x, y, width, height, name, value, index } = props;
                        const entry = treemapData.find(d => d.name === name);
                        const bgColor = entry ? (PIE_COLORS[entry.key] || FALLBACK_COLORS[index % FALLBACK_COLORS.length]) : FALLBACK_COLORS[0];
                        const realValue = entry ? entry.value : 0;
                        const pct = typeTotal > 0 && realValue > 0 ? ((realValue / typeTotal) * 100).toFixed(1) + '%' : '-';

                        return (
                          <g>
                            <rect
                              x={Math.round(x)}
                              y={Math.round(y)}
                              width={Math.round(width)}
                              height={Math.round(height)}
                              rx={6}
                              style={{ fill: bgColor, stroke: '#fff', strokeWidth: 2.5 }}
                            />
                            <foreignObject x={Math.round(x)} y={Math.round(y)} width={Math.round(width)} height={Math.round(height)}>
                              <div style={{ width: '100%', height: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: 4, boxSizing: 'border-box' }}>
                                <span style={{ color: '#fff', fontSize: width > 60 ? 14 : 10, fontWeight: 900, textShadow: '0 1px 4px rgba(0,0,0,0.35)', textAlign: 'center', lineHeight: 1.2, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', maxWidth: '100%' }}>
                                  {name}
                                </span>
                                {width > 35 && height > 30 && (
                                  <span style={{ color: 'rgba(255,255,255,0.92)', fontSize: width > 60 ? 12 : 9, fontWeight: 700, textShadow: '0 1px 3px rgba(0,0,0,0.3)', marginTop: 2 }}>
                                    {value === 0 ? '-' : pct}
                                  </span>
                                )}
                              </div>
                            </foreignObject>
                          </g>
                        );
                      }}
                    />
                  </ResponsiveContainer>
                ) : (
                  <div className="w-full h-full bg-gray-50 rounded-xl flex flex-col items-center justify-center text-gray-400">
                    <span className="text-[10px] opacity-60">暂无数据</span>
                  </div>
                )}
              </div>
            </motion.div>

            {/* 横向柱状图 (3列) */}
            <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.45 }}
              className="col-span-3 bg-white rounded-2xl shadow-sm p-4 flex flex-col">
              <p className="text-xs text-gray-400 mb-3">违规类型对比</p>
              {typeSummary.length === 0 ? (
                <div className="flex-1 flex items-center justify-center"><p className="text-xs text-gray-300">暂无数据</p></div>
              ) : (
                <div className="flex-1 min-h-[160px]">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={typeSummary} layout="vertical" margin={{ top: 0, right: 20, left: 10, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" horizontal={false} />
                      <XAxis type="number" tick={{ fontSize: 11, fill: '#9ca3af' }} axisLine={false} tickLine={false} allowDecimals={false} />
                      <YAxis type="category" dataKey="name" tick={{ fontSize: 11, fill: '#6b7280' }} axisLine={false} tickLine={false} width={65} />
                      <Tooltip formatter={(value: any) => [`${value} 次`, '违规次数']}
                        contentStyle={{ borderRadius: 12, fontSize: 12, border: '1px solid #e5e7eb' }} />
                      <Bar dataKey="value" radius={[0, 6, 6, 0]} animationDuration={800} barSize={16}>
                        {typeSummary.map((entry, i) => (
                          <Cell key={entry.name} fill={PIE_COLORS[entry.key] || FALLBACK_COLORS[i % FALLBACK_COLORS.length]} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}
            </motion.div>

          </div>

        </div>
      </div>

      {/* ====== 详情弹窗 ====== */}
      {selectedViolation && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}
          className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-[60] p-4"
          onClick={() => setSelectedViolation(null)}>
          <motion.div initial={{ scale: 0.9, opacity: 0 }} animate={{ scale: 1, opacity: 1 }}
            className="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl" onClick={e => e.stopPropagation()}>
            <div className="aspect-video bg-gray-100 rounded-xl mb-4 overflow-hidden">
              {selectedViolation.image_path ? (
                <img src={`http://localhost:8000/violation_records/${selectedViolation.image_path.split(/[\/\\]/).pop()}`}
                  className="w-full h-full object-contain" alt="violation detail" />
              ) : (
                <div className="w-full h-full flex items-center justify-center">
                  {(() => { const info = actionLabels[selectedViolation.action] || actionLabels.drowsy; const Icon = info.icon; return <Icon className="w-8 h-8 text-gray-300" /> })()}
                </div>
              )}
            </div>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-400">时间</span>
                <span className="text-gray-700">{selectedViolation.timestamp.replace('T', ' ').substring(0, 19)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">类型</span>
                <span className="text-gray-700">{actionLabels[selectedViolation.action]?.label || selectedViolation.action}</span>
              </div>
              {selectedViolation.confidence && (
                <div className="flex justify-between">
                  <span className="text-gray-400">置信度</span>
                  <span className="text-gray-700">{Math.round(selectedViolation.confidence * 100)}%</span>
                </div>
              )}
              <div className="flex justify-between">
                <span className="text-gray-400">来源</span>
                <span className={clsx('px-2 py-0.5 rounded-full text-xs font-medium',
                  selectedViolation.source === 'stream' ? 'bg-green-50 text-green-600' : 'bg-blue-50 text-blue-600')}>
                  {selectedViolation.source === 'stream' ? '📹 实时监控' : '📁 离线检测'}
                </span>
              </div>
            </div>
            <div className="mt-6 flex justify-end">
              <Button variant="ghost" size="sm" onClick={() => setSelectedViolation(null)}>关闭</Button>
            </div>
          </motion.div>
        </motion.div>
      )}
    </div>
  )
}
