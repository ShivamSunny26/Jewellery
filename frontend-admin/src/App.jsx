import { Routes, Route, Navigate, useNavigate, Link, NavLink, useLocation } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { api } from './api.js'
import Login from './pages/Login.jsx'
import Ornaments from './pages/Ornaments.jsx'
import OrnamentEdit from './pages/OrnamentEdit.jsx'
import Categories from './pages/Categories.jsx'
import Rates from './pages/Rates.jsx'
import Enquiries from './pages/Enquiries.jsx'
import Account from './pages/Account.jsx'
import ShopSettings from './pages/ShopSettings.jsx'
import Banners from './pages/Banners.jsx'
import Recommendations from './pages/Recommendations.jsx'
import InstallApp from './components/InstallApp.jsx'

const navigation = [
  { to: '/ornaments', label: 'Products', icon: '◇' },
  { to: '/categories', label: 'Categories', icon: '▦' },
  { to: '/rates', label: 'Gold & Silver Rates', icon: '₹' },
  { to: '/banners', label: 'Banners', icon: '▧' },
  { to: '/enquiries', label: 'Enquiries', icon: '✉' },
  { to: '/recommendations', label: 'Recommendations', icon: '✦' },
  { to: '/shop-settings', label: 'Shop Settings', icon: '⚙' },
]

function AuthGuard({ children }) {
  const [status, setStatus] = useState('loading')
  useEffect(() => {
    let cancelled = false
    api.me()
      .then(() => { if (!cancelled) setStatus('ok') })
      .catch(() => { if (!cancelled) setStatus('noauth') })
    return () => { cancelled = true }
  }, [])
  if (status === 'loading') return <div className="loading"><div className="spinner" />Checking session…</div>
  if (status === 'noauth') return <Navigate to="/login" replace />
  return children
}

export default function App() {
  const navigate = useNavigate()
  const location = useLocation()
  const [admin, setAdmin] = useState(null)

  useEffect(() => {
    let cancelled = false
    api.me().then((a) => { if (!cancelled) setAdmin(a) }).catch(() => {})
    return () => { cancelled = true }
  }, [])

  useEffect(() => {
    const on401 = () => {
      setAdmin(null)
      if (window.location.pathname !== '/login') navigate('/login', { replace: true })
    }
    window.addEventListener('auth:401', on401)
    return () => window.removeEventListener('auth:401', on401)
  }, [navigate])

  const onLogin = (a) => { setAdmin(a); navigate('/ornaments') }

  async function onLogout() {
    try { await api.logout() } catch {}
    setAdmin(null)
    navigate('/login')
  }

  if (location.pathname === '/login' && admin) return <Navigate to="/ornaments" replace />
  const isLogin = location.pathname === '/login'

  return (
    <div className="admin-shell">
      {!isLogin && (
        <>
          <header className="ahead">
            <Link to="/ornaments" className="brand">Shree <span>Om</span> Jwellers <small>ADMIN</small></Link>
            <div className="who">
              <InstallApp />
              <Link to="/account" className="who-link" title="Account settings">{admin?.full_name || admin?.username || 'Admin'}</Link>
              <button onClick={onLogout} className="logout-btn">Logout</button>
            </div>
          </header>
          <nav className="admin-nav" aria-label="Admin navigation">
            {navigation.map((item) => (
              <NavLink key={item.to} to={item.to} className={({ isActive }) => 'admin-nav-link' + (isActive ? ' active' : '')}>
                <span aria-hidden="true">{item.icon}</span>{item.label}
              </NavLink>
            ))}
            <NavLink to="/account" className={({ isActive }) => 'admin-nav-link account-nav' + (isActive ? ' active' : '')}>
              <span aria-hidden="true">◉</span>Account
            </NavLink>
          </nav>
        </>
      )}
      <main className={isLogin ? 'login-main' : 'admin-main'}>
        <Routes>
          <Route path="/login" element={<Login onLogin={onLogin} />} />
          <Route path="/" element={<Navigate to="/ornaments" replace />} />
          <Route path="/ornaments" element={<AuthGuard><Ornaments /></AuthGuard>} />
          <Route path="/ornaments/new" element={<AuthGuard><OrnamentEdit /></AuthGuard>} />
          <Route path="/ornaments/:id" element={<AuthGuard><OrnamentEdit /></AuthGuard>} />
          <Route path="/categories" element={<AuthGuard><Categories /></AuthGuard>} />
          <Route path="/rates" element={<AuthGuard><Rates /></AuthGuard>} />
          <Route path="/enquiries" element={<AuthGuard><Enquiries /></AuthGuard>} />
          <Route path="/recommendations" element={<AuthGuard><Recommendations /></AuthGuard>} />
          <Route path="/account" element={<AuthGuard><Account admin={admin} onProfileUpdate={setAdmin} /></AuthGuard>} />
          <Route path="/shop-settings" element={<AuthGuard><ShopSettings /></AuthGuard>} />
          <Route path="/banners" element={<AuthGuard><Banners /></AuthGuard>} />
          <Route path="*" element={<Navigate to="/ornaments" replace />} />
        </Routes>
      </main>
      {!isLogin && <footer className="afoot">© 2026 Shree Om Jwellers · Admin</footer>}
    </div>
  )
}
