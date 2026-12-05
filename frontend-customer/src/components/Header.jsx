import { useEffect } from 'react'
import { Link, NavLink, useLocation } from 'react-router-dom'
import { useHomepageData } from '../context/HomepageDataContext.jsx'
import { useWishlist } from '../lib/store.js'

export default function Header({ menuOpen, setMenuOpen }) {
  const { data: homepage } = useHomepageData()
  const wishlist = useWishlist()
  const cats = homepage.categories || []
  const shopSettings = homepage.shopSettings
  const location = useLocation()

  useEffect(() => {
    setMenuOpen(false)
  }, [location.pathname, setMenuOpen])

  useEffect(() => {
    if (!menuOpen) return undefined
    const onKey = (event) => {
      if (event.key === 'Escape') setMenuOpen(false)
    }
    const previousOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    window.addEventListener('keydown', onKey)
    return () => {
      document.body.style.overflow = previousOverflow
      window.removeEventListener('keydown', onKey)
    }
  }, [menuOpen, setMenuOpen])

  const closeMenu = () => setMenuOpen(false)
  const linkClass = ({ isActive }) => `drawer-link${isActive ? ' active' : ''}`

  return (
    <>
      <header className="header">
        <Link to="/" className="brand" aria-label="Shree Om Jwellers home">
          SHREE <span>OM</span>
          <small>JWELLERS</small>
        </Link>
        <div className="header-actions">
          <Link to="/wishlist" className="collection-header-wishlist" aria-label={`Open wishlist${wishlist.list.length ? `, ${wishlist.list.length} saved pieces` : ''}`}>
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M20.8 8.8c0 5-8.8 11-8.8 11s-8.8-6-8.8-11A4.8 4.8 0 0 1 12 6.1a4.8 4.8 0 0 1 8.8 2.7Z" />
            </svg>
            {wishlist.list.length > 0 && <span>{wishlist.list.length > 99 ? '99+' : wishlist.list.length}</span>}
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
          <button className="drawer-mask" aria-label="Close menu" onClick={closeMenu} />
          <aside className="drawer" role="dialog" aria-modal="true" aria-label="Main menu">
            <div className="drawer-heading">
              <Link to="/" className="brand" aria-label="Shree Om Jwellers home" onClick={closeMenu}>
                SHREE <span>OM</span><small>JWELLERS</small>
              </Link>
              <button className="drawer-close" aria-label="Close menu" onClick={closeMenu}>×</button>
            </div>

            <div className="drawer-scroll">
              <section className="drawer-section drawer-discover">
                <p className="drawer-section-label">DISCOVER</p>
                <div className="drawer-primary-links">
                  <NavLink to="/" end className={linkClass} onClick={closeMenu}>
                    <span className="drawer-link-icon">⌂</span><span>Home</span><span className="drawer-arrow">›</span>
                  </NavLink>
                  <NavLink to="/search" className={linkClass} onClick={closeMenu}>
                    <span className="drawer-link-icon">⌕</span><span>Explore all jewellery</span><span className="drawer-arrow">›</span>
                  </NavLink>
                  <NavLink to="/wishlist" className={linkClass} onClick={closeMenu}>
                    <span className="drawer-link-icon">♡</span><span>Your wishlist</span><span className="drawer-arrow">›</span>
                  </NavLink>
                </div>
              </section>

              <section className="drawer-section">
                <div className="drawer-section-heading">
                  <div>
                    <p className="drawer-section-label">FIND YOUR STYLE</p>
                    <h3>Shop by category</h3>
                  </div>
                  <span className="drawer-count">{cats.length} {cats.length === 1 ? 'category' : 'categories'}</span>
                </div>
                {cats.length > 0 ? (
                  <div className="drawer-category-grid">
                    {cats.map((category) => (
                      <NavLink
                        key={category.id}
                        to={`/category/${category.slug}`}
                        className={({ isActive }) => `drawer-category${isActive ? ' active' : ''}`}
                        onClick={closeMenu}
                      >
                        <span>{category.name}</span><span aria-hidden="true">↗</span>
                      </NavLink>
                    ))}
                  </div>
                ) : (
                  <p className="drawer-empty">Categories will appear here when available.</p>
                )}
                <Link to="/search" className="drawer-view-all" onClick={closeMenu}>
                  View complete collection <span>→</span>
                </Link>
              </section>

              <section className="drawer-section">
                <p className="drawer-section-label">HELP & INFORMATION</p>
                <div className="drawer-utility-grid">
                  <NavLink to="/rates" className={linkClass} onClick={closeMenu}>
                    <span className="drawer-link-icon">◈</span><span>Today's gold & silver rates</span><span className="drawer-arrow">›</span>
                  </NavLink>
                  <NavLink to="/enquire" className={linkClass} onClick={closeMenu}>
                    <span className="drawer-link-icon">✉</span><span>Product enquiry</span><span className="drawer-arrow">›</span>
                  </NavLink>
                  {(shopSettings?.address_enabled || shopSettings?.map_enabled) && (
                    <NavLink to="/store" className={linkClass} onClick={closeMenu}>
                      <span className="drawer-link-icon">⌖</span><span>Visit our store</span><span className="drawer-arrow">›</span>
                    </NavLink>
                  )}
                </div>
              </section>

              <div className="drawer-store-card">
                <span className="drawer-store-mark">✦</span>
                <div>
                  <strong>Shree Om Jwellers</strong>
                  <p>Discover timeless gold & silver craftsmanship.</p>
                  <small>Purchases completed in-store</small>
                </div>
              </div>
            </div>
          </aside>
        </>
      )}
    </>
  )
}
