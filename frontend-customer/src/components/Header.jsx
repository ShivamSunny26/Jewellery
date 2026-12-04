import { useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { api } from '../api.js'

function SearchIcon() {
  return (
    <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
      <circle cx="11" cy="11" r="7" />
      <line x1="16.5" y1="16.5" x2="21" y2="21" />
    </svg>
  )
}

export default function Header({ menuOpen, setMenuOpen }) {
  const [cats, setCats] = useState([])
  const [shopSettings, setShopSettings] = useState(null)
  const location = useLocation()

  useEffect(() => {
    api.categories().then(setCats).catch(() => {})
    api.shopSettings().then(setShopSettings).catch(() => {})
  }, [])

  useEffect(() => {
    setMenuOpen(false)
  }, [location.pathname, setMenuOpen])

  useEffect(() => {
    if (!menuOpen) return undefined
    const onKey = (event) => {
      if (event.key === 'Escape') setMenuOpen(false)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [menuOpen, setMenuOpen])

  return (
    <>
      <header className="header">
        <Link to="/" className="brand" aria-label="Shree Om Jwellers home">
          SHREE <span>OM</span>
          <small>JWELLERS</small>
        </Link>
        <div className="header-actions">
          <Link to="/search" className="icon-btn" aria-label="Search the collection">
            <SearchIcon />
          </Link>
          <button
            className="hamburger"
            aria-label="Open menu"
            aria-expanded={menuOpen}
            onClick={() => setMenuOpen(true)}
          >
            <span /><span /><span />
          </button>
        </div>
      </header>

      {menuOpen && (
        <>
          <button className="drawer-mask" aria-label="Close menu" onClick={() => setMenuOpen(false)} />
          <div className="drawer" role="dialog" aria-modal="true" aria-label="Main menu">
            <div className="drawer-heading">
              <div className="brand">SHREE <span>OM</span><small>JWELLERS</small></div>
              <button className="drawer-close" aria-label="Close menu" onClick={() => setMenuOpen(false)}>×</button>
            </div>
            <nav>
              <Link to="/" onClick={() => setMenuOpen(false)}>Home</Link>
              <Link to="/search" onClick={() => setMenuOpen(false)}>Shop all jewellery</Link>
              {cats.map((category) => (
                <Link key={category.id} to={`/category/${category.slug}`} onClick={() => setMenuOpen(false)}>
                  {category.name}
                </Link>
              ))}
              <Link to="/rates" onClick={() => setMenuOpen(false)}>Today's rates</Link>
              <Link to="/wishlist" onClick={() => setMenuOpen(false)}>Wishlist</Link>
              <Link to="/enquire" onClick={() => setMenuOpen(false)}>Enquire</Link>
              {(shopSettings?.address_enabled || shopSettings?.map_enabled) && (
                <Link to="/store" onClick={() => setMenuOpen(false)}>Visit our store</Link>
              )}
            </nav>
            <div className="store-tag">
              Premium gold &amp; silver ornaments.<br />
              All purchases completed in-store.
            </div>
          </div>
        </>
      )}
    </>
  )
}
