import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useHomepageData } from '../context/HomepageDataContext.jsx'
import OrnamentCard from '../components/OrnamentCard.jsx'
import { GridSkeleton } from '../components/Skeletons.jsx'
import { getRecent, removeRecent, subscribe } from '../lib/store.js'

export default function Home() {
  const [activeBanner, setActiveBanner] = useState(0)
  const [recent, setRecent] = useState([])
  const { data: homepage, loading, error: err } = useHomepageData()
  const cats = homepage.categories
  const featured = homepage.newestOrnaments
  const banners = homepage.banners

  useEffect(() => {
    document.title = 'Shree Om Jwellers — Gold & Silver Jewellery Catalogue'
    setRecent(getRecent())
    const unsubscribe = subscribe(() => setRecent(getRecent()))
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
  const rates = homepage.rates
  const rateUpdated = rates?.gold?.updated_at || rates?.silver?.updated_at
  const rateDate = rateUpdated ? new Date(rateUpdated).toLocaleString('en-IN', { day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' }) : null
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

      <section className="home-rates" aria-labelledby="home-rates-title">
        <div className="home-rates-heading">
          <div>
            <p className="eyebrow">A DAILY GUIDE</p>
            <h2 id="home-rates-title">Today’s precious metal rates</h2>
          </div>
          <Link to="/rates" aria-label="View rate history">HISTORY <span>→</span></Link>
        </div>
        <div className="home-rate-grid">
          <article className="home-rate-card home-rate-gold">
            <span className="home-rate-symbol">Au</span>
            <div><span className="home-rate-label">GOLD</span><strong>{rates?.gold ? `₹${Number(rates.gold.rate_value).toLocaleString('en-IN')}` : 'Rate unavailable'}</strong><small>{rates?.gold?.unit || 'Rate not updated'}</small></div>
          </article>
          <article className="home-rate-card home-rate-silver">
            <span className="home-rate-symbol">Ag</span>
            <div><span className="home-rate-label">SILVER</span><strong>{rates?.silver ? `₹${Number(rates.silver.rate_value).toLocaleString('en-IN')}` : 'Rate unavailable'}</strong><small>{rates?.silver?.unit || 'Rate not updated'}</small></div>
          </article>
        </div>
        <p className="home-rate-note">{rateDate ? `Last updated ${rateDate}` : 'Rates will appear here when updated by the store.'} · Please confirm the latest rate in store.</p>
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

      <section className="home-section featured-section home-arrivals-section">
        <div className="home-section-heading">
          <div>
            <p className="eyebrow">JUST ADDED TO OUR SHOWCASE</p>
            <h2>New arrivals</h2>
          </div>
          <Link to="/search?sort=newest">VIEW ALL <span>→</span></Link>
        </div>
        {err ? (
          <div className="error-box">
            Could not load the collection.{' '}
            <button className="link-btn" onClick={() => window.location.reload()}>Retry</button>
          </div>
        ) : loading ? (
          <GridSkeleton count={4} />
        ) : featured.length === 0 ? (
          <div className="empty">New designs are being prepared. Please visit us again.</div>
        ) : (
          <div className="home-product-strip" aria-label="New arrivals">
            {featured.map((ornament) => <OrnamentCard key={ornament.id} o={ornament} />)}
          </div>
        )}
      </section>

      {(homepage.categoryCollections || []).map((collection) => (
        <section className="home-section home-category-collection" key={collection.category.id}>
          <div className="home-section-heading">
            <div>
              <p className="eyebrow">EXPLORE BY STYLE</p>
              <h2>{collection.category.name}</h2>
            </div>
            <Link to={`/category/${collection.category.slug}`}>VIEW ALL <span>→</span></Link>
          </div>
          <div className="home-product-strip" aria-label={collection.category.name + ' collection'}>
            {collection.ornaments.map((ornament) => (
              <OrnamentCard key={ornament.id} o={ornament} />
            ))}
          </div>
        </section>
      ))}

      <section className="home-section home-upcoming-section">
        <div className="home-upcoming-card">
          <span className="home-upcoming-kicker">A LITTLE MORE TO LOOK FORWARD TO</span>
          <h2>Coming soon</h2>
          <p>New designs are being prepared for our collection. Keep an eye on this space for the latest additions.</p>
          <Link to="/search">EXPLORE THE CURRENT COLLECTION <span>→</span></Link>
        </div>
      </section>

      <section className="home-trust">
        <div><span>✦</span><strong>QUALITY CRAFTSMANSHIP</strong></div>
        <div><span>✦</span><strong>PERSONAL IN-STORE SERVICE</strong></div>
        <p>Crafted with care. Chosen to last.</p>
      </section>
    </div>
  )
}
