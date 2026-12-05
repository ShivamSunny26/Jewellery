import { Link, useLocation } from 'react-router-dom'
import { useWishlist } from '../lib/store.js'

function HomeIcon() {
  return <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1z" /></svg>
}
function ShopIcon() {
  return <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 8.5h18l-1.4 12H4.4L3 8.5Z" /><path d="M8 9V6a4 4 0 0 1 8 0v3" /></svg>
}
function HeartIcon() {
  return <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.8 8.8c0 5-8.8 11-8.8 11s-8.8-6-8.8-11A4.8 4.8 0 0 1 12 6.1a4.8 4.8 0 0 1 8.8 2.7Z" /></svg>
}
function MenuIcon() {
  return <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16" /></svg>
}

export default function BottomNav({ onMenuClick }) {
  const location = useLocation()
  const wishlist = useWishlist()
  const isHome = location.pathname === '/'
  const isShop = location.pathname === '/search' || location.pathname.startsWith('/category/')
  const isSaved = location.pathname === '/wishlist'

  return (
    <nav className="mobile-bottom-nav" aria-label="Primary navigation">
      <Link to="/" className={isHome ? 'active' : ''} aria-current={isHome ? 'page' : undefined}>
        <HomeIcon /><span>HOME</span>
      </Link>
      <Link to="/search" className={isShop ? 'active' : ''} aria-current={isShop ? 'page' : undefined}>
        <ShopIcon /><span>SHOP</span>
      </Link>
      <Link to="/wishlist" className={isSaved ? 'active' : ''} aria-current={isSaved ? 'page' : undefined}>
        <span className="bottom-nav-icon-wrap">
          <HeartIcon />
          {wishlist.list.length > 0 && <span className="bottom-nav-count">{wishlist.list.length > 99 ? '99+' : wishlist.list.length}</span>}
        </span>
        <span>SAVED</span>
      </Link>
      <button type="button" onClick={onMenuClick} aria-label="Open menu">
        <MenuIcon /><span>MENU</span>
      </button>
    </nav>
  )
}
