import { Routes, Route, Navigate } from 'react-router-dom'
import { useState, createContext, useContext } from 'react'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import { User } from './types'

// Auth Context
interface AuthContextType {
  user: User | null;
  login: (username: string) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | null>(null)

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth must be used within AuthProvider')
  return context
}

function App() {
  const [user, setUser] = useState<User | null>(() => {
    const stored = localStorage.getItem('dms_user')
    return stored ? JSON.parse(stored) : null
  })

  const login = (username: string) => {
    const user = { username }
    setUser(user)
    localStorage.setItem('dms_user', JSON.stringify(user))
  }

  const logout = () => {
    setUser(null)
    localStorage.removeItem('dms_user')
  }

  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      <div className="h-screen w-screen overflow-x-hidden overflow-y-auto bg-[#F5F5F7]">
      <Routes>
        <Route
          path="/login"
          element={user ? <Navigate to="/dashboard" replace /> : <Login />}
        />
        <Route
          path="/dashboard"
          element={user ? <Dashboard /> : <Navigate to="/login" replace />}
        />
        <Route path="*" element={<Navigate to={user ? "/dashboard" : "/login"} replace />} />
      </Routes>
      </div>
    </AuthContext.Provider>
  )
}

export default App
