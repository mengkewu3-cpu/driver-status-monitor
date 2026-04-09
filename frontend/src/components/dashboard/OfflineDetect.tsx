import { useState, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import Button from '../common/Button'
import { Image, Video, FileX, CheckCircle, Loader } from 'lucide-react'
import { clsx } from 'clsx'
import { detectService } from '../../services/detectService'

interface FileItem {
  id: string
  name: string
  type: 'image' | 'video'
  size: number
  status: 'pending' | 'processing' | 'done' | 'error'
  fileObj?: File
  result?: any
  preview?: string
}

// --- 违规图片边界框渲染组件 ---
const ImagePreviewWithBBox = ({ src, detections }: { src: string, detections: any[] }) => {
  const [dim, setDim] = useState({ w: 1, h: 1 })
  
  return (
    <div className="mt-3 relative inline-block border rounded-lg overflow-hidden shadow-sm">
      <img 
        src={src} 
        alt="preview" 
        className="max-h-64 object-contain block" 
        onLoad={(e) => {
          setDim({ w: e.currentTarget.naturalWidth || 1, h: e.currentTarget.naturalHeight || 1 })
        }}
      />
      
      {/* 坐标系转换为百分比后直接贴附在图片上方 */}
      {dim.w > 1 && detections?.map((det: any, idx: number) => {
        const xPercent = (det.bbox[0] / dim.w) * 100
        const yPercent = (det.bbox[1] / dim.h) * 100
        const wPercent = ((det.bbox[2] - det.bbox[0]) / dim.w) * 100
        const hPercent = ((det.bbox[3] - det.bbox[1]) / dim.h) * 100
        
        return (
          <div 
            key={idx} 
            className="absolute border-2 border-red-500 pointer-events-none rounded-[1px] shadow-sm"
            style={{
              left: `${xPercent}%`,
              top: `${yPercent}%`,
              width: `${wPercent}%`,
              height: `${hPercent}%`,
            }}
          >
            <span className="absolute -top-5 left-[-2px] bg-red-500 text-white text-[10px] px-1.5 py-0.5 rounded-t-md whitespace-nowrap shadow-sm font-semibold">
              {det.class_name} {Math.round(det.confidence * 100)}%
            </span>
          </div>
        )
      })}
    </div>
  )
}

export default function OfflineDetect() {
  const [files, setFiles] = useState<FileItem[]>([])
  const [isDragging, setIsDragging] = useState(false)
  const [isProcessing, setIsProcessing] = useState(false)

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(true)
  }, [])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
  }, [])

  const processFile = useCallback((file: File): FileItem => {
    const isImage = file.type.startsWith('image/')

    return {
      id: Math.random().toString(36).substr(2, 9),
      name: file.name,
      type: isImage ? 'image' : 'video' as const,
      size: file.size,
      status: 'pending',
      fileObj: file,
      preview: isImage ? URL.createObjectURL(file) : undefined
    }
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)

    const droppedFiles = Array.from(e.dataTransfer.files)
      .filter(f => f.type.startsWith('image/') || f.type.startsWith('video/'))
      .map(processFile)

    setFiles(prev => [...prev, ...droppedFiles])
  }, [processFile])

  const handleFileSelect = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const selectedFiles = Array.from(e.target.files).map(processFile)
      setFiles(prev => [...prev, ...selectedFiles])
      e.target.value = ''
    }
  }, [processFile])

  const handleProcess = async () => {
    setIsProcessing(true)

    for (const file of files) {
      if (file.status === 'pending' && file.fileObj) {
        setFiles(prev => prev.map(f =>
          f.id === file.id ? { ...f, status: 'processing' } : f
        ))

        try {
          const result = file.type === 'image' 
            ? await detectService.uploadImage(file.fileObj)
            : await detectService.uploadVideo(file.fileObj)
            
          setFiles(prev => prev.map(f =>
            f.id === file.id ? { ...f, status: 'done', result } : f
          ))
        } catch (error) {
          console.error("检测失败:", error)
          setFiles(prev => prev.map(f =>
            f.id === file.id ? { ...f, status: 'error' } : f
          ))
        }
      }
    }

    setIsProcessing(false)
  }

  const handleRemove = (id: string) => {
    setFiles(prev => prev.filter(f => f.id !== id))
  }

  return (
    <div className="w-full max-w-2xl mx-auto mt-8">
      <p className="text-gray-500 text-sm text-center mb-6">
        上传本地图片进行批量检测
      </p>

      <div className="grid grid-cols-2 gap-4">
        {/* Drop zone - Image */}
        <motion.div
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          animate={{
            borderColor: isDragging ? '#007AFF' : '#E5E7EB',
            backgroundColor: isDragging ? '#F0F7FF' : '#FAFAFA'
          }}
          className={clsx(
            'border-2 border-dashed rounded-2xl p-8 text-center transition-colors cursor-pointer',
            isDragging ? 'border-apple-blue' : 'border-gray-200'
          )}
        >
          <input
            type="file"
            multiple
            accept="image/*"
            onChange={handleFileSelect}
            className="hidden"
            id="file-upload-image"
          />

          <label htmlFor="file-upload-image" className="cursor-pointer">
            <div className="flex flex-col items-center">
              <div className={clsx(
                'w-16 h-16 rounded-2xl flex items-center justify-center mb-4 transition-colors',
                isDragging ? 'bg-apple-blue/10' : 'bg-gray-100'
              )}>
                <Image className={clsx('w-8 h-8', isDragging ? 'text-apple-blue' : 'text-gray-400')} />
              </div>
              <p className="text-base font-semibold text-gray-900 mb-1">
                上传图片
              </p>
              <p className="text-xs text-gray-500">
                支持 JPG, PNG
              </p>
            </div>
          </label>
        </motion.div>

        {/* Drop zone - Video */}
        <motion.div
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          animate={{
            borderColor: isDragging ? '#a855f7' : '#E5E7EB',
            backgroundColor: isDragging ? '#faf5ff' : '#FAFAFA'
          }}
          className={clsx(
            'border-2 border-dashed rounded-2xl p-8 text-center transition-colors cursor-pointer',
            isDragging ? 'border-purple-500' : 'border-gray-200'
          )}
        >
          <input
            type="file"
            multiple
            accept="video/*"
            onChange={handleFileSelect}
            className="hidden"
            id="file-upload-video"
          />

          <label htmlFor="file-upload-video" className="cursor-pointer">
            <div className="flex flex-col items-center">
              <div className={clsx(
                'w-16 h-16 rounded-2xl flex items-center justify-center mb-4 transition-colors',
                isDragging ? 'bg-purple-100' : 'bg-gray-100'
              )}>
                <Video className={clsx('w-8 h-8', isDragging ? 'text-purple-500' : 'text-gray-400')} />
              </div>
              <p className="text-base font-semibold text-gray-900 mb-1">
                上传视频
              </p>
              <p className="text-xs text-gray-500">
                支持 MP4, AVI
              </p>
            </div>
          </label>
        </motion.div>
      </div>

      {/* File list */}
      <AnimatePresence>
        {files.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="space-y-4"
          >
            <div className="flex items-center justify-between">
              <p className="text-sm text-gray-500">
                已选择 {files.length} 个文件
              </p>
              <Button
                onClick={handleProcess}
                disabled={isProcessing || files.every(f => f.status !== 'pending')}
                isLoading={isProcessing}
                size="sm"
              >
                {isProcessing ? '处理中' : '开始检测'}
              </Button>
            </div>

            <div className="space-y-2">
              {files.map((file) => (
                <motion.div
                  key={file.id}
                  layout
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 20 }}
                  className="flex items-center gap-3 p-3 bg-gray-50 rounded-xl"
                >
                  <div className={clsx(
                    'w-9 h-9 rounded-lg flex items-center justify-center',
                    file.type === 'image' ? 'bg-blue-50' : 'bg-purple-50'
                  )}>
                    {file.type === 'image' ? (
                      <Image className="w-4 h-4 text-blue-500" />
                    ) : (
                      <Video className="w-4 h-4 text-purple-500" />
                    )}
                  </div>

                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-800 truncate">
                      {file.name}
                    </p>
                    {file.result && file.result.success && file.result.count > 0 && (
                      <div className="flex flex-col gap-1 mt-1">
                        <div className="flex items-center gap-2">
                           <span className="px-2 py-0.5 rounded-full bg-blue-100 text-blue-600 text-xs font-semibold">
                             检出 {file.result.count} 个目标
                           </span>
                           <span className="text-xs text-red-500 font-medium">
                             {file.result.message}
                           </span>
                        </div>
                        <div className="flex flex-wrap gap-1 mt-1">
                          {file.result.detections.slice(0, 3).map((det: any, idx: number) => (
                             <span key={idx} className="text-xs text-gray-500 bg-gray-100 px-1.5 py-0.5 rounded shadow-sm">
                               {det.class_name} ({Math.round(det.confidence * 100)}%)
                             </span>
                          ))}
                          {file.result.detections.length > 3 && (
                             <span className="text-xs text-gray-400">...</span>
                          )}
                        </div>
                      </div>
                    )}
                    {file.result && file.result.success && file.result.count === 0 && (
                      <p className="text-xs text-green-500 mt-1 font-medium">画面正常，未检测到任何目标</p>
                    )}
                    
                    {file.preview && file.status === 'done' && (
                      <ImagePreviewWithBBox 
                        src={file.preview} 
                        detections={file.result?.detections || []} 
                      />
                    )}
                  </div>

                  <div>
                    {file.status === 'pending' && (
                      <button
                        onClick={() => handleRemove(file.id)}
                        className="p-1.5 hover:bg-gray-200 rounded-lg text-gray-400 hover:text-red-500 transition-colors"
                      >
                        <FileX className="w-4 h-4" />
                      </button>
                    )}
                    {file.status === 'processing' && (
                      <Loader className="w-4 h-4 text-apple-blue animate-spin" />
                    )}
                    {file.status === 'done' && (
                      <CheckCircle className="w-4 h-4 text-green-500" />
                    )}
                    {file.status === 'error' && (
                      <span className="text-xs text-red-500">检测失败</span>
                    )}
                  </div>
                </motion.div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
