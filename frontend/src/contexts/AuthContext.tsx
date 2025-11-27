import React, { createContext, useContext, useState, useEffect } from 'react'
import { authApi, TokenResponse } from '../api/auth'
import toast from 'react-hot-toast'

interface User {
  email: string
  id: number
}

interface AuthContextType {
  user: User | null
  loading: boolean
  login: (email: string, password: string) => Promise<void>
  register: (email: string, password: string) => Promise<void>
  logout: () => void
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Check if user is already logged in
    const token = localStorage.getItem('token')
    if (token) {
      // Decode token to get user info (simple JWT decode)
      try {
        const payload = JSON.parse(atob(token.split('.')[1]))
        setUser({ email: payload.sub, id: payload.user_id })
      } catch (error) {
        localStorage.removeItem('token')
      }
    }
    setLoading(false)
  }, [])

  const login = async (email: string, password: string) => {
    try {
      const response: TokenResponse = await authApi.login({ email, password })
      localStorage.setItem('token', response.access_token)
      
      // Decode token to get user info
      const payload = JSON.parse(atob(response.access_token.split('.')[1]))
      setUser({ email: payload.sub, id: payload.user_id })
      
      toast.success('Logged in successfully!')
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Login failed')
      throw error
    }
  }

  const register = async (email: string, password: string) => {
    try {
      const response: TokenResponse = await authApi.register({ email, password })
      localStorage.setItem('token', response.access_token)
      
      // Decode token to get user info
      const payload = JSON.parse(atob(response.access_token.split('.')[1]))
      setUser({ email: payload.sub, id: payload.user_id })
      
      toast.success('Account created successfully!')
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Registration failed')
      throw error
    }
  }

  const logout = () => {
    localStorage.removeItem('token')
    setUser(null)
    toast.success('Logged out successfully')
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}

