import { forwardRef, useImperativeHandle, useState, useRef, useEffect, useCallback } from 'react'
import { motion } from 'framer-motion'
import { Play, Square, Wifi, Camera, CameraOff } from 'lucide-react'
import { clsx } from 'clsx'
import { VIOLATION_CLASSES, MIN_CONFIDENCE_THRESHOLD, API_CONFIG } from '../../config/alertConfig'

type MonitorStatus = 'idle' | 'connecting' | 'running' | 'error'

interface Detection {
  class_id: number
  class_name: string
  confidence: number
  bbox: number[]
}

interface WSResponse {
  detections: Detection[]
  count: number
  violations: any[]
  violation_count: number
  new_event_count: number
  active_violations: string[]
  fps: number
  process_time_ms: number
  frame_id: number
  error?: string
}

interface VideoMonitorProps {
  isFullScreen?: boolean
  isPreview?: boolean
  hideInlineControls?: boolean
  onSpeak?: (className: string) => void
  onDetections?: (detections: Detection[]) => void
  onActiveViolationsChange?: (violations: string[]) => void
  onStatusChange?: (info: { statusText: string; statusColor: string; animate: boolean; fps: number; violations: number; running: boolean }) => void
}

export interface VideoMonitorHandle {
  start: () => Promise<void>
  stop: () => void
}

// 违规类别颜色映射
const classColors: Record<string, string> = {
  fatigue: '#EF4444',
  drowsy: '#EF4444',
  'head drop': '#A855F7',
  head_drop: '#A855F7',
  phone: '#F97316',
  smoking: '#EAB308',
  distracted: '#EC4899',
  drinking: '#06B6D4',
  yawn: '#F59E0B',
  awake: '#22C55E',
}

const ACTIVE_VIOLATION_CLASSES = new Set([
  ...VIOLATION_CLASSES,
  'fatigue',
  'drinking',
  'head_drop',
])

const getActiveViolations = (data: WSResponse) => {
  const fromBackend = data.active_violations?.filter(name => name && name !== 'awake') || []
  const fromDetections = (data.detections || [])
    .filter(det => ACTIVE_VIOLATION_CLASSES.has(det.class_name) && det.confidence >= MIN_CONFIDENCE_THRESHOLD)
    .map(det => det.class_name)

  return Array.from(new Set([...fromBackend, ...fromDetections]))
}

const VideoMonitor = forwardRef<VideoMonitorHandle, VideoMonitorProps>(function VideoMonitor(
  { isFullScreen = false, isPreview = false, hideInlineControls = false, onSpeak, onDetections, onActiveViolationsChange, onStatusChange },
  ref
) {
  const [status, setStatus] = useState<MonitorStatus>('idle')
  const [fps, setFps] = useState(0)
  const [violationCount, setViolationCount] = useState(0)
  const [cameraError, setCameraError] = useState('')
  const [detections, setDetections] = useState<Detection[]>([])

  const videoRef = useRef<HTMLVideoElement>(null)
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const overlayRef = useRef<HTMLCanvasElement>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const captureIntervalRef = useRef<number | null>(null)
  const isRunningRef = useRef(false)

  // 清理所有资源
  const cleanup = useCallback(() => {
    isRunningRef.current = false

    if (captureIntervalRef.current) {
      clearInterval(captureIntervalRef.current)
      captureIntervalRef.current = null
    }

    if (wsRef.current) {
      wsRef.current.close()
      wsRef.current = null
    }

    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop())
      streamRef.current = null
    }

    if (videoRef.current) {
      videoRef.current.srcObject = null
    }

    // 清空叠加层
    if (overlayRef.current) {
      const ctx = overlayRef.current.getContext('2d')
      ctx?.clearRect(0, 0, overlayRef.current.width, overlayRef.current.height)
    }

    onActiveViolationsChange?.([])
  }, [onActiveViolationsChange])

  // 组件卸载时清理
  useEffect(() => {
    return () => cleanup()
  }, [cleanup])

  // 在 overlay canvas 上绘制检测框
  const drawDetections = useCallback((dets: Detection[], videoWidth: number, videoHeight: number) => {
    const overlay = overlayRef.current
    if (!overlay) return

    overlay.width = videoWidth
    overlay.height = videoHeight
    const ctx = overlay.getContext('2d')
    if (!ctx) return

    ctx.clearRect(0, 0, videoWidth, videoHeight)

    for (const det of dets) {
      const [x1, y1, x2, y2] = det.bbox
      const w = x2 - x1
      const h = y2 - y1
      const color = classColors[det.class_name] || '#EF4444'

      // 绘制边界框
      ctx.strokeStyle = color
      ctx.lineWidth = 2.5
      ctx.strokeRect(x1, y1, w, h)

      // 绘制标签背景
      const label = `${det.class_name} ${Math.round(det.confidence * 100)}%`
      ctx.font = 'bold 13px Inter, system-ui, sans-serif'
      const textWidth = ctx.measureText(label).width
      const labelHeight = 20
      ctx.fillStyle = color
      ctx.fillRect(x1 - 1, y1 - labelHeight - 2, textWidth + 10, labelHeight)

      // 绘制标签文字
      ctx.fillStyle = '#FFFFFF'
      ctx.fillText(label, x1 + 4, y1 - 6)
    }
  }, [])

  // 启动监控
  const handleStart = async () => {
    setStatus('connecting')
    setCameraError('')
    setViolationCount(0)
    setDetections([])
    onActiveViolationsChange?.([])

    // 1) 获取摄像头
    let stream: MediaStream
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480, facingMode: 'user' }
      })
    } catch (err: any) {
      console.error('摄像头获取失败:', err)
      setCameraError(err.name === 'NotAllowedError' ? '请允许使用摄像头' : '无法访问摄像头')
      setStatus('error')
      return
    }

    streamRef.current = stream

    if (videoRef.current) {
      videoRef.current.srcObject = stream
      await videoRef.current.play()
    }

    // 2) 建立 WebSocket
    const ws = new WebSocket(`${API_CONFIG.WS_URL}/api/stream/ws`)
    wsRef.current = ws

    ws.onopen = () => {
      console.log('✅ WebSocket 已连接')
      setStatus('running')
      isRunningRef.current = true

      // 3) 开始定时抓帧 → 发送
      const sendFrame = () => {
        if (!isRunningRef.current || !videoRef.current || !canvasRef.current || ws.readyState !== WebSocket.OPEN) return

        const video = videoRef.current
        const canvas = canvasRef.current
        canvas.width = video.videoWidth || 640
        canvas.height = video.videoHeight || 480

        const ctx = canvas.getContext('2d')
        if (!ctx) return

        ctx.drawImage(video, 0, 0, canvas.width, canvas.height)
        const base64 = canvas.toDataURL('image/jpeg', 0.7)

        ws.send(JSON.stringify({ frame: base64 }))
      }

      // 约 5 FPS 发送帧 (每 200ms)
      captureIntervalRef.current = window.setInterval(sendFrame, 200)
    }

    ws.onmessage = (event) => {
      try {
        const data: WSResponse = JSON.parse(event.data)
        if (data.fps) setFps(Math.round(data.fps))
        onActiveViolationsChange?.(getActiveViolations(data))
        if (data.detections) {
          setDetections(data.detections)
          // 在 overlay 上绘制检测框
          const video = videoRef.current
          if (video) {
            drawDetections(data.detections, video.videoWidth || 640, video.videoHeight || 480)
          }

          // 语音播报：通过 Dashboard 传入的共享 speak 函数触发
          if (onSpeak) {
            data.detections.forEach((det) => {
              if (VIOLATION_CLASSES.includes(det.class_name) && det.confidence >= MIN_CONFIDENCE_THRESHOLD) {
                onSpeak(det.class_name)
              }
            })
          }

          if (onDetections && data.new_event_count > 0) {
            onDetections(data.detections)
          }
        }
        if (data.new_event_count > 0) {
          setViolationCount(prev => prev + data.new_event_count)
        }
      } catch (e) {
        console.error('解析 WebSocket 消息失败:', e)
      }
    }

    ws.onerror = (err) => {
      console.error('WebSocket 错误:', err)
      setCameraError('WebSocket 连接失败，请检查后端服务是否运行')
      setStatus('error')
      cleanup()
    }

    ws.onclose = () => {
      console.log('🔌 WebSocket 已关闭')
      if (isRunningRef.current) {
        // 非主动关闭 → 标记错误
        setStatus('error')
        setCameraError('WebSocket 连接断开')
        cleanup()
      }
    }
  }

  const handleStop = () => {
    cleanup()
    setStatus('idle')
    setFps(0)
    setDetections([])
    onActiveViolationsChange?.([])
  }

  useImperativeHandle(ref, () => ({
    start: handleStart,
    stop: handleStop,
  }))

  const statusConfig = {
    idle: { color: 'bg-gray-400', text: '等待启动', animate: false },
    connecting: { color: 'bg-yellow-500', text: '连接中...', animate: true },
    running: { color: 'bg-green-500', text: '监控中', animate: true },
    error: { color: 'bg-red-500', text: '连接错误', animate: false },
  }

  const currentStatus = statusConfig[status]

  // 上报状态给父组件
  useEffect(() => {
    onStatusChange?.({
      statusText: currentStatus.text,
      statusColor: currentStatus.color,
      animate: currentStatus.animate,
      fps,
      violations: violationCount,
      running: status === 'running' || status === 'connecting'
    })
  }, [status, fps, violationCount])

  // ====== 视频 + 叠加层渲染（普通函数，非组件，避免 re-render 时卸载 DOM）======
  const renderVideoArea = (className: string) => (
    <div className={clsx(
      'relative overflow-hidden',
      status === 'idle' ? 'bg-gradient-to-br from-slate-800 via-slate-900 to-gray-900' : 'bg-gray-900',
      className
    )}>
      {/* 网格装饰（仅空闲态） */}
      {status === 'idle' && (
        <div className="absolute inset-0 opacity-[0.04]" style={{
          backgroundImage: 'linear-gradient(rgba(255,255,255,.1) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.1) 1px, transparent 1px)',
          backgroundSize: '40px 40px'
        }} />
      )}

      {/* 真实 video 元素 */}
      <video ref={videoRef} className="w-full h-full object-contain" autoPlay playsInline muted
        style={{ display: status === 'running' || status === 'connecting' ? 'block' : 'none' }} />
      <canvas ref={canvasRef} className="hidden" />
      <canvas ref={overlayRef}
        className="absolute inset-0 w-full h-full object-contain pointer-events-none"
        style={{ display: status === 'running' ? 'block' : 'none' }} />

      {/* 空闲占位 */}
      {status === 'idle' && (
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <div className="relative mb-4">
            <div className="absolute inset-0 rounded-full bg-white/5 animate-ping" style={{ animationDuration: '3s' }} />
            <div className="relative p-5 rounded-full bg-white/[0.07] border border-white/10">
              <Camera className="w-8 h-8 text-gray-400" />
            </div>
          </div>
          {isPreview && (
            <p className="text-gray-400 text-sm font-medium mb-1">点击进入实时监控</p>
          )}
          <p className="text-gray-500/60 text-xs">YOLOv8-CBAM · 驾驶员行为分析</p>
        </div>
      )}

      {status === 'connecting' && (
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <Wifi className="w-10 h-10 text-yellow-400 animate-pulse mb-3" />
          <p className="text-yellow-400 text-sm">正在连接摄像头与后端...</p>
        </div>
      )}

      {status === 'error' && (
        <div className="absolute inset-0 flex flex-col items-center justify-center text-red-400">
          <CameraOff className="w-10 h-10 mb-3" />
          <p className="text-sm">{cameraError || '连接失败'}</p>
          <button onClick={handleStart}
            className="mt-4 px-4 py-2 bg-white/10 hover:bg-white/20 rounded-full text-white text-sm border border-white/20">
            重试
          </button>
        </div>
      )}

      {/* 实时检测信息叠加 */}
      {status === 'running' && detections.length > 0 && (
        <div className="absolute top-3 right-3 bg-black/60 backdrop-blur-sm rounded-lg px-3 py-2 text-xs text-white space-y-0.5">
          {detections.map((det, i) => (
            <div key={i} className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full" style={{ backgroundColor: classColors[det.class_name] || '#EF4444' }} />
              <span>{det.class_name}</span>
              <span className="text-white/60">{Math.round(det.confidence * 100)}%</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )

  // ====== 预览模式 (Bento Grid) ======
  if (isPreview) {
    return (
      <div className="h-full flex flex-col">
        <div className="grid grid-cols-3 gap-3 mb-4">
          <div className="bg-white/50 backdrop-blur-sm rounded-2xl p-3">
            <p className="text-xs text-gray-500">FPS</p>
            <p className="text-xl font-semibold text-gray-900">{fps}</p>
          </div>
          <div className="bg-white/50 backdrop-blur-sm rounded-2xl p-3">
            <p className="text-xs text-gray-500">今日违规</p>
            <p className="text-xl font-semibold text-red-500">{violationCount}</p>
          </div>
          <div className="bg-white/50 backdrop-blur-sm rounded-2xl p-3">
            <p className="text-xs text-gray-500">状态</p>
            <p className="text-sm font-medium text-gray-600">{currentStatus.text}</p>
          </div>
        </div>

        {renderVideoArea('flex-1 rounded-2xl min-h-[200px]')}

        {status === 'idle' && (
          <div className="absolute bottom-3 left-1/2 -translate-x-1/2 z-10">
            <motion.button
              onClick={handleStart}
              className="flex items-center gap-2 px-4 py-2 bg-white/10 hover:bg-white/20 border border-white/20 rounded-full text-white text-sm backdrop-blur-sm"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <Play className="w-3 h-3" />
              启动
            </motion.button>
          </div>
        )}
      </div>
    )
  }

  // ====== 全屏模式 ======
  if (isFullScreen) {
    return (
      <div className="w-full max-w-2xl mx-auto flex flex-col pb-20">
        {/* 顶部状态栏 */}
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-3">
            <h2 className="text-xl font-semibold text-gray-900">实时监控</h2>
            <div className="flex items-center gap-2 px-3 py-1 bg-white/60 backdrop-blur-sm rounded-full">
              <div className={clsx(
                'w-2 h-2 rounded-full',
                currentStatus.color,
                currentStatus.animate && 'animate-pulse'
              )} />
              <span className="text-sm font-medium text-gray-600">{currentStatus.text}</span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="flex items-center gap-3 px-3 py-1.5 bg-white/60 backdrop-blur-sm rounded-xl">
              <div className="text-center">
                <p className="text-[10px] text-gray-500">FPS</p>
                <p className="text-sm font-semibold text-gray-900">{fps}</p>
              </div>
              <div className="w-px h-6 bg-gray-200" />
              <div className="text-center">
                <p className="text-[10px] text-gray-500">违规</p>
                <p className="text-sm font-semibold text-red-500">{violationCount}</p>
              </div>
            </div>
          </div>
        </div>

        {/* 视频区域 */}
        {renderVideoArea('w-full aspect-video rounded-2xl shadow-xl')}

        {/* 控制栏 */}
        <div className="flex justify-center mt-6">
          {status === 'idle' && (
            <motion.button
              onClick={handleStart}
              className="flex items-center gap-3 px-8 py-4 bg-gray-900 hover:bg-gray-800
                         rounded-full text-white font-medium shadow-lg transition-all duration-300"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <Play className="w-5 h-5" />
              启动监控
            </motion.button>
          )}
          {(status === 'running' || status === 'connecting') && (
            <motion.button
              onClick={handleStop}
              className="flex items-center gap-2 px-6 py-3 bg-red-500/90 hover:bg-red-500
                         rounded-full text-white font-medium backdrop-blur-sm
                         shadow-lg transition-all duration-300"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <Square className="w-4 h-4" />
              停止监控
            </motion.button>
          )}
        </div>
      </div>
    )
  }

  // ====== 默认模式（嵌入式） ======
  return (
    <div className="flex flex-col h-full gap-3">
      {/* 视频区域 (填满剩余空间) */}
      <div className="flex-1 relative min-h-0">
        {renderVideoArea('w-full h-full rounded-2xl')}

        {/* 停止按钮（运行时叠加在视频右上角） */}
        {!hideInlineControls && (status === 'running' || status === 'connecting') && (
          <motion.button
            onClick={handleStop}
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            className="absolute top-3 right-3 z-10 flex items-center gap-1.5 px-3 py-1 bg-red-500/80 hover:bg-red-500 backdrop-blur-sm rounded-lg text-white text-[11px] font-medium transition-colors"
            whileTap={{ scale: 0.95 }}
          >
            <Square className="w-3 h-3" />
            停止
          </motion.button>
        )}

        {/* 启动按钮（仅空闲时叠加在视频中央） */}
        {!hideInlineControls && status === 'idle' && (
          <div className="absolute bottom-4 left-1/2 -translate-x-1/2 z-10">
            <motion.button
              onClick={handleStart}
              className="flex items-center gap-2 px-6 py-2.5 bg-white/90 hover:bg-white rounded-full text-gray-900 font-medium shadow-lg backdrop-blur-sm transition-all"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <Play className="w-4 h-4" />
              启动监控
            </motion.button>
          </div>
        )}
      </div>
    </div>
  )
})

export default VideoMonitor

