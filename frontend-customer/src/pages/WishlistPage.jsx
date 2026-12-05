import { useEffect } from 'react'
import { Link } from 'react-router-dom'
import MasonryGrid from '../components/MasonryGrid.jsx'
import { useWishlist } from '../lib/store.js'

export default function WishlistPage() {
  const { list } = useWishlist()

  useEffect(() => {
    document.title = `Wishlist · Shree Om Jwellers`
  }, [])

  return (
    <>
      <section className="collection-intro collection-intro--category">
        <span className="collection-kicker">YOUR PERSONAL SHORTLIST</span>
        <h1>Your Wishlist</h1>
        <p>
          {list.length
            ? `${list.length} saved piece${list.length === 1 ? '' : 's'} · stored on this device`
            : 'Saved on this device — no account needed.'}
        </p>
      </section>

      {list.length === 0 ? (
        <div className="empty">
          Tap the <span className="heart-demo">♡</span> on any piece to save it here.
          <div style={{ marginTop: '16px' }}>
            <Link to="/search" className="btn-gold">Browse the collection</Link>
          </div>
        </div>
      ) : (
        <div className="section collection-wishlist-results">
          <MasonryGrid items={list} />
        </div>
      )}
    </>
  )
}
