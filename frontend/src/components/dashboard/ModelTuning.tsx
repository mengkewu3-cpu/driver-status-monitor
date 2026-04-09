import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import Button from '../common/Button'
import { Save, RotateCcw, CheckCircle, AlertCircle } from 'lucide-react'
import { clsx } from 'clsx'
import { modelService } from '../../services/modelService'

export default function ModelTuning() {
  const [confidence, setConfidence] = useState(0.25)
  const [iou, setIou] = useState(0.5)
  const [hasChanges, setHasChanges] = useState(false)
  const [isSaving, setIsSaving] = useState(false)
  const [saved, setSaved] = useState(false)
  const [error, setError] = useState('')
  const [modelInfo, setModelInfo] = useState<{
    model_loaded: boolean
    device: string
    cuda_available: boolean
    model_path?: string
  } | null>(null)

  // 页面加载时拉取当前配置和模型健康状态
  useEffect(() => {
    modelService.getConfig().then(data => {
      setConfidence(data.confidence ?? data.conf ?? 0.25)
      setIou(data.iou ?? 0.5)
    }).catch(err => {
      console.error('获取模型配置失败:', err)
      setError('无法连接后端，使用默认值')
    })

    modelService.getHealth().then(data => {
      setModelInfo(data)
    }).catch(console.error)
  }, [])

  const handleConfidenceChange = (value: number) => {
    setConfidence(value)
    setHasChanges(true)
    setSaved(false)
    setError('')
  }

  const handleIouChange = (value: number) => {
    setIou(value)
    setHasChanges(true)
    setSaved(false)
    setError('')
  }

  const handleReset = async () => {
    try {
      const data = await modelService.getConfig()
      setConfidence(data.confidence ?? data.conf ?? 0.25)
      setIou(data.iou ?? 0.5)
      setHasChanges(false)
      setSaved(false)
      setError('')
    } catch {
      setConfidence(0.25)
      setIou(0.5)
      setHasChanges(false)
    }
  }

  const handleSave = async () => {
    setIsSaving(true)
    setError('')
    try {
      await modelService.updateConfig(confidence, iou)
      setIsSaving(false)
      setHasChanges(false)
      setSaved(true)
      setTimeout(() => setSaved(false), 2000)
    } catch (err) {
      console.error('保存配置失败:', err)
      setIsSaving(false)
      setError('保存失败，请检查后端服务')
    }
  }

  return (
    <div className="w-full max-w-2xl mx-auto mt-8 space-y-6">
      <p className="text-gray-500 text-sm text-center">
        调整检测参数以优化模型性能
      </p>

      {error && (
        <div className="flex items-center gap-2 text-xs text-red-500 bg-red-50 px-3 py-2 rounded-xl">
          <AlertCircle className="w-3.5 h-3.5 flex-shrink-0" />
          {error}
        </div>
      )}

      {/* Confidence Slider */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-gray-700">置信度阈值</span>
          <span className={clsx(
            'px-2 py-0.5 rounded-md text-xs font-medium',
            confidence >= 0.5 ? 'bg-green-50 text-green-600' :
            confidence >= 0.3 ? 'bg-yellow-50 text-yellow-600' :
            'bg-red-50 text-red-600'
          )}>
            {confidence.toFixed(2)}
          </span>
        </div>

        <input
          type="range"
          min="0"
          max="1"
          step="0.01"
          value={confidence}
          onChange={(e) => handleConfidenceChange(parseFloat(e.target.value))}
          className="w-full h-1.5 bg-gray-200 rounded-full appearance-none cursor-pointer accent-gray-800"
        />

        <p className="text-xs text-gray-400">
          较高值减少误检，建议 0.3 - 0.6
        </p>
      </div>

      {/* IoU Slider */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-gray-700">交并比阈值</span>
          <span className="px-2 py-0.5 rounded-md text-xs font-medium bg-gray-100 text-gray-600">
            {iou.toFixed(2)}
          </span>
        </div>

        <input
          type="range"
          min="0"
          max="1"
          step="0.01"
          value={iou}
          onChange={(e) => handleIouChange(parseFloat(e.target.value))}
          className="w-full h-1.5 bg-gray-200 rounded-full appearance-none cursor-pointer accent-gray-800"
        />

        <p className="text-xs text-gray-400">
          用于去除重复检测框，建议 0.4 - 0.6
        </p>
      </div>

      {/* Model Info - Live from backend */}
      <div className="p-4 bg-gray-50 rounded-2xl">
        <p className="text-xs text-gray-400 mb-3">模型信息</p>
        <div className="grid grid-cols-2 gap-3">
          <div>
            <p className="text-[10px] text-gray-400">架构</p>
            <p className="text-sm font-medium text-gray-700">YOLOv8-CBAM</p>
          </div>
          <div>
            <p className="text-[10px] text-gray-400">设备</p>
            <p className="text-sm font-medium text-gray-700">
              {modelInfo ? (modelInfo.cuda_available ? 'GPU (CUDA)' : 'CPU') : '—'}
            </p>
          </div>
          <div>
            <p className="text-[10px] text-gray-400">状态</p>
            <p className={clsx('text-sm font-medium', modelInfo?.model_loaded ? 'text-green-600' : 'text-red-500')}>
              {modelInfo ? (modelInfo.model_loaded ? '✅ 已加载' : '❌ 未加载') : '加载中...'}
            </p>
          </div>
          <div>
            <p className="text-[10px] text-gray-400">类别数</p>
            <p className="text-sm font-medium text-gray-700">7 类</p>
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="flex items-center justify-between pt-2">
        <Button variant="ghost" size="sm" onClick={handleReset}>
          <RotateCcw className="w-3 h-3 mr-1" />
          重置
        </Button>

        <div className="flex items-center gap-2">
          {saved && (
            <motion.div
              initial={{ opacity: 0, x: 10 }}
              animate={{ opacity: 1, x: 0 }}
              className="flex items-center gap-1 text-green-600 text-xs"
            >
              <CheckCircle className="w-3 h-3" />
              已保存
            </motion.div>
          )}
          <Button
            onClick={handleSave}
            disabled={!hasChanges}
            isLoading={isSaving}
            size="sm"
          >
            <Save className="w-3 h-3 mr-1" />
            保存
          </Button>
        </div>
      </div>
    </div>
  )
}
