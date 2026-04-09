import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { Eye, EyeOff, Shield, AlertCircle } from 'lucide-react'
import Button from '../components/common/Button'
import Input from '../components/common/Input'
import { useAuth } from '../App'

// Hardcoded credentials
const VALID_USERNAME = 'admin'
const VALID_PASSWORD = '123456'

export default function Login() {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const navigate = useNavigate()
  const { login } = useAuth()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')

    if (!username || !password) {
      setError('请输入用户名和密码')
      return
    }

    setIsLoading(true)

    // Simulate network delay
    await new Promise(resolve => setTimeout(resolve, 800))

    if (username === VALID_USERNAME && password === VALID_PASSWORD) {
      login(username)
      navigate('/dashboard', { replace: true })
    } else {
      setError('用户名或密码错误')
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex">
      {/* Left Side - Brand */}
      <motion.div
        className="hidden lg:flex lg:w-1/2 bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900 flex-col justify-center items-center relative overflow-hidden"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.8 }}
      >
        {/* Decorative elements */}
        <div className="absolute inset-0 opacity-10">
          <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-apple-blue rounded-full blur-3xl" />
          <div className="absolute bottom-1/4 right-1/4 w-64 h-64 bg-purple-500 rounded-full blur-3xl" />
        </div>

        <motion.div
          className="relative z-10 text-center px-12"
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3, duration: 0.6 }}
        >
          <div className="flex justify-center mb-8">
            <Shield className="w-24 h-24 text-white/90" strokeWidth={1.5} />
          </div>
          <h1 className="text-5xl font-semibold text-white mb-4 tracking-tight">
            Driver Status
          </h1>
          <p className="text-xl text-gray-400 font-light">
            智能驾驶员状态监控系统
          </p>
          <p className="mt-6 text-sm text-gray-500">
            Powered by YOLOv8 + CBAM
          </p>
        </motion.div>
      </motion.div>

      {/* Right Side - Login Form */}
      <motion.div
        className="w-full lg:w-1/2 flex items-center justify-center p-8 bg-apple-bg"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.5 }}
      >
        <AnimatePresence mode="wait">
          <motion.div
            key="login-form"
            className="w-full max-w-md"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.4 }}
          >
            {/* Mobile logo */}
            <div className="lg:hidden flex items-center justify-center mb-8">
              <Shield className="w-12 h-12 text-gray-800" strokeWidth={1.5} />
            </div>

            <div className="text-center mb-10">
              <h2 className="text-3xl font-semibold text-gray-900 mb-2">
                欢迎回来
              </h2>
              <p className="text-gray-500">
                请登录以继续使用系统
              </p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-6">
              <Input
                label="用户名"
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="请输入用户名"
                autoComplete="username"
              />

              <div className="relative">
                <Input
                  label="密码"
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="请输入密码"
                  autoComplete="current-password"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-4 top-[42px] text-gray-400 hover:text-gray-600 transition-colors"
                >
                  {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                </button>
              </div>

              <AnimatePresence>
                {error && (
                  <motion.div
                    initial={{ opacity: 0, y: -10 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -10 }}
                    className="flex items-center gap-2 p-3 bg-red-50 text-red-600 rounded-apple text-sm"
                  >
                    <AlertCircle size={18} />
                    {error}
                  </motion.div>
                )}
              </AnimatePresence>

              <Button
                type="submit"
                className="w-full"
                size="lg"
                isLoading={isLoading}
              >
                登录
              </Button>
            </form>

            <p className="mt-8 text-center text-sm text-gray-400">
              演示账号: admin / 123456
            </p>
          </motion.div>
        </AnimatePresence>
      </motion.div>
    </div>
  )
}
