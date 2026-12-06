import { Routes, Route, useLocation } from 'react-router-dom'
import { useEffect, useState } from 'react'
import Home from './pages/Home.jsx'
import CategoryPage from './pages/CategoryPage.jsx'
import OrnamentDetail from './pages/OrnamentDetail.jsx'
import EnquiryPage from './pages/EnquiryPage.jsx'
import StoreInfo from './pages/StoreInfo.jsx'
import SearchPage from './pages/SearchPage.jsx'
import RatesPage from './pages/RatesPage.jsx'
import WishlistPage from './pages/WishlistPage.jsx'
import NotFound from './pages/NotFound.jsx'
import RateBubbles from './components/RateBubbles.jsx'
import Header from './components/Header.jsx'
import Footer from './components/Footer.jsx'
import BottomNav from './components/BottomNav.jsx'
import WhatsAppFab from './components/WhatsAppFab.jsx'
import { ToastProvider } from './components/Toasts.jsx'
import { HomepageDataProvider } from './context/HomepageDataContext.jsx'

function ScrollManager() {
  const { pathname, search } = useLocation()
  useEffect(() => {
    window.scrollTo(0, 0)
    let link = document.querySelector("link[rel='canonical']")
    if (!link) {
      link = document.createElement('link')
      link.rel = 'canonical'
      document.head.appendChild(link)
    }
    link.href = `${window.location.origin}${pathname}${search}`
  }, [pathname, search])
  return null
}

export default function App() {
  const [menuOpen, setMenuOpen] = useState(false)
  const location = useLocation()
  const isOrnamentDetail = location.pathname.startsWith('/ornament/')
  const isHomePage = location.pathname === '/'
  return (
    <ToastProvider>
      <HomepageDataProvider>
      <div className={`app maxw ${isOrnamentDetail ? 'app-product-detail' : ''}`}>
        <ScrollManager />
        {!isOrnamentDetail && <Header menuOpen={menuOpen} setMenuOpen={setMenuOpen} />}
        <main>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/category/:slug" element={<CategoryPage />} />
            <Route path="/ornament/:id" element={<OrnamentDetail />} />
            <Route path="/search" element={<SearchPage />} />
            <Route path="/rates" element={<RatesPage />} />
            <Route path="/wishlist" element={<WishlistPage />} />
            <Route path="/enquire" element={<EnquiryPage />} />
            <Route path="/store" element={<StoreInfo />} />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </main>
        {!isOrnamentDetail && <Footer />}
        {!isOrnamentDetail && <BottomNav onMenuClick={() => setMenuOpen(true)} />}
        {isHomePage && <RateBubbles />}
        {!isOrnamentDetail && <WhatsAppFab />}
      </div>
      </HomepageDataProvider>
    </ToastProvider>
  )
}
