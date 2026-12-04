import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'
import OrnamentCard from '../components/OrnamentCard.jsx'
import { GridSkeleton } from '../components/Skeletons.jsx'
import { getRecent, removeRecent, subscribe } from '../lib/store.js'

export default function Home() {
  const [cats, setCats] = useState([])
  const [featured, setFeatured] = useState([])
  const [banners, setBanners] = useState([])
  const [activeBanner, setActiveBanner] = useState(0)
  const [recent, setRecent] = useState([])
  const [loading, setLoading] = useState(true)
  const [err, setErr] = useState(null)

  useEffect(() => {
    document.title = 'Shree Om Jwellers — Gold & Silver Jewellery Catalogue'
    setRecent(getRecent())
    const unsubscribe = subscribe(() => setRecent(getRecent()))
    Promise.all([
      api.categories(),
      api.ornaments({ sort: 'newest', page_size: 6 }),
      api.banners().catch(() => [])
    ])
      .then(([categories, ornaments, homepageBanners]) => {
        setCats(categories)
        setFeatured(ornaments.items || [])
        setBanners(homepageBanners || [])
      })
      .catch((error) => setErr(error.message))
      .finally(() => setLoading(false))
    return unsubscribe
  }, [])

  const heroImage = featured.find((item) => item.thumbnail_url)?.thumbnail_url

  useEffect(() => {
    if (banners.length < 2) return undefined
    const timer = window.setInterval(() => {
      setActiveBanner(index => (index + 1) % banners.length)
    }, 5000)
    return () => window.clearInterval(timer)
  }, [banners.length])

  const currentBanner = banners[activeBanner]
  const bannerLink = currentBanner?.button_link || '/search'
  const bannerCta = currentBanner?.button_text || 'Explore collection'
  const bannerContent = currentBanner ? (
    <>
      <img src={currentBanner.image_url} alt={currentBanner.title || 'Shree Om Jwellers collection'} />
      <div className="campaign-caption">
        <span>SHREE OM JWELLERS</span>
        <strong>{currentBanner.title}</strong>
        {currentBanner.subtitle && <p>{currentBanner.subtitle}</p>}
        {currentBanner.button_text && <span className="campaign-cta">{bannerCta} <b>→</b></span>}
      </div>
    </>
  ) : (
    <>
      {heroImage ? <img src={heroImage} alt="Featured jewellery from Shree Om Jwellers" /> : <div className="campaign-placeholder" aria-hidden="true">SHREE OM</div>}
      <div className="campaign-caption"><span>TIMELESS COLLECTION</span><strong>Made to be treasured.</strong></div>
    </>
  )

  return (
    <div className="home-mobile">
      <div className="home-announcement">
        <span>✦</span> GOLD &amp; SILVER JEWELLERY <span>✦</span> VISIT US IN STORE
      </div>

      <div className="home-search-wrap">
        <Link to="/search" className="home-search" aria-label="Search jewellery">
          <span className="home-search-icon" aria-hidden="true">⌕</span>
          <span>Search jewellery, gemstones…</span>
          <span className="home-search-arrow" aria-hidden="true">↗</span>
        </Link>
      </div>

      <section className="home-hero-copy">
        <p className="eyebrow">THE EMERALD EDIT · SHREE OM JWELLERS</p>
        <h1>Jewellery that<br /><em>becomes your legacy.</em></h1>
        <p className="hero-description">
          Timeless craftsmanship for your most meaningful moments.
        </p>
        <Link to="/search" className="hero-cta">EXPLORE COLLECTION <span>→</span></Link>
      </section>

      {currentBanner ? (
        <section className="homepage-carousel" aria-label="Featured collections">
          <div className="campaign-visual" key={currentBanner.id}>
            {currentBanner.button_link ? (
              currentBanner.button_link.startsWith('https://') ? (
                <a className="campaign-image-link" href={bannerLink} target="_blank" rel="noopener noreferrer" aria-label={currentBanner.title}>{bannerContent}</a>
              ) : (
                <Link className="campaign-image-link" to={bannerLink} aria-label={currentBanner.title}>{bannerContent}</Link>
              )
            ) : bannerContent}
          </div>
          {banners.length > 1 && (
            <div className="carousel-controls" aria-label="Choose banner slide">
              <button type="button" aria-label="Previous banner" onClick={() => setActiveBanner(i => (i - 1 + banners.length) % banners.length)}>‹</button>
              <div className="carousel-dots">
                {banners.map((banner, index) => (
                  <button key={banner.id} type="button" className={index === activeBanner ? 'active' : ''} aria-label={'Show slide ' + (index + 1)} aria-current={index === activeBanner ? 'true' : undefined} onClick={() => setActiveBanner(index)} />
                ))}
              </div>
              <button type="button" aria-label="Next banner" onClick={() => setActiveBanner(i => (i + 1) % banners.length)}>›</button>
            </div>
          )}
        </section>
      ) : (
        <Link to="/search" className="campaign-visual" aria-label="Explore the jewellery collection">{bannerContent}</Link>
      )}

      <section className="home-section">
        <div className="home-section-heading">
          <h2>Shop by category</h2>
          <Link to="/search">VIEW ALL <span>→</span></Link>
        </div>
        <div className="home-category-list">
          {cats.map((category) => (
            <Link key={category.id} to={`/category/${category.slug}`} className="home-category-chip">
              {category.name}
            </Link>
          ))}
          {!cats.length && !loading && <Link to="/search" className="home-category-chip">Explore collection</Link>}
        </div>
      </section>

      {recent.length > 0 && (
        <section className="home-section">
          <div className="home-section-heading">
            <h2>Recently viewed</h2>
          </div>
          <div className="recent-strip">
            {recent.map((item) => (
              <div key={item.id} className="recent-entry">
                <button
                  type="button"
                  className="recent-remove"
                  aria-label={`Remove ${item.name} from recently viewed`}
                  title="Remove from recently viewed"
                  onClick={() => removeRecent(item.id)}
                >×</button>
                <Link to={`/ornament/${item.id}`} className="recent-item">
                  {item.thumbnail ? (
                    <img src={item.thumbnail} alt={item.name} loading="lazy" />
                  ) : (
                    <div className="card-fallback small" aria-hidden="true">SOJ</div>
                  )}
                  <span>{item.name}</span>
                </Link>
              </div>
            ))}
          </div>
        </section>
      )}

      <section className="home-section featured-section">
        <div className="home-section-heading">
          <h2>Curated for you</h2>
          <Link to="/search">VIEW ALL <span>→</span></Link>
        </div>
        {err ? (
          <div className="error-box">
            Could not load the collection.{' '}
            <button className="link-btn" onClick={() => window.location.reload()}>Retry</button>
          </div>
        ) : loading ? (
          <GridSkeleton count={4} />
        ) : featured.length === 0 ? (
          <div className="empty">Collection coming soon. Visit us in store.</div>
        ) : (
          <div className="grid">
            {featured.map((ornament) => <OrnamentCard key={ornament.id} o={ornament} />)}
          </div>
        )}
      </section>

      <section className="home-trust">
        <div><span>✦</span><strong>QUALITY CRAFTSMANSHIP</strong></div>
        <div><span>✦</span><strong>PERSONAL IN-STORE SERVICE</strong></div>
        <p>Crafted with care. Chosen to last.</p>
      </section>
    </div>
  )
}
