import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useHomepageData } from '../context/HomepageDataContext.jsx'
import MasonryGrid from '../components/MasonryGrid.jsx'
import { GridSkeleton } from '../components/Skeletons.jsx'
import { getRecent, removeRecent, subscribe } from '../lib/store.js'
import { api } from '../api.js'

export default function Home() {
  const [activeBanner, setActiveBanner] = useState(0)
  const [recent, setRecent] = useState([])
  const [trendingItems, setTrendingItems] = useState([])
  const [occasionSections, setOccasionSections] = useState([])
  const { data: homepage, loading, error: err } = useHomepageData()
  const cats = homepage.categories || []
  const featured = homepage.newestOrnaments || []
  const banners = homepage.banners || []
  const collections = homepage.categoryCollections || []

  useEffect(() => {
    let active = true
    Promise.all([api.trending(10), api.occasions()]).then(async ([trendingResult, occasions]) => {
      const sections = await Promise.all((occasions || []).map(async occasion => {
        try { const result = await api.occasionProducts(occasion.slug, 8); return { ...occasion, items: result.items || [] } }
        catch { return { ...occasion, items: [] } }
      }))
      if (!active) return
      setTrendingItems(trendingResult.items || [])
      setOccasionSections(sections.filter(section => section.items.length))
    }).catch(() => {})
    return () => { active = false }
  }, [])

  useEffect(() => {
    document.title = 'Shree Om Jwellers — Gold & Silver Jewellery Catalogue'
    setRecent(getRecent())
    const unsubscribe = subscribe(() => setRecent(getRecent()))
    return unsubscribe
  }, [])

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
      {featured[0]?.thumbnail_url ? <img src={featured[0].thumbnail_url} alt="Featured jewellery from Shree Om Jwellers" /> : <div className="campaign-placeholder">SHREE OM</div>}
      <div className="campaign-caption"><span>TIMELESS COLLECTION</span><strong>Made to be treasured.</strong></div>
    </>
  )

  const categoryImage = (category) => {
    const group = collections.find(item => item.category.id === category.id)
    return group?.ornaments?.find(item => item.thumbnail_url)?.thumbnail_url || featured.find(item => item.thumbnail_url)?.thumbnail_url
  }
  const occasionCards = [
    { title: 'Wedding edit', subtitle: 'For your special moments', item: featured[0] },
    { title: 'Everyday elegance', subtitle: 'A little beauty, every day', item: featured[1] || featured[0] },
    { title: 'Gold classics', subtitle: 'Timeless designs', item: featured[2] || featured[0] },
    { title: 'Statement pieces', subtitle: 'Made to be noticed', item: featured[3] || featured[0] }
  ].filter(card => card.item?.thumbnail_url)

  return (
    <div className="home-mobile home-editorial">
      <div className="home-announcement">
        <span>✦</span> SHREE OM JWELLERS <span>✦</span> TIMELESS GOLD &amp; SILVER
      </div>

      <div className="home-search-wrap">
        <Link to="/search" className="home-search" aria-label="Search jewellery">
          <span className="home-search-icon" aria-hidden="true">⌕</span>
          <span>Search jewellery, designs…</span>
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

      <section className="home-editorial-promos">
        <div className="home-editorial-heading">
          <span>CURATED FOR YOU</span>
          <h2>Shree Om Collections</h2>
          <p>Discover designs chosen to become part of your story.</p>
        </div>
        <div className="home-promo-rail">
          {collections.slice(0, 2).map((collection, index) => {
            const image = collection.ornaments.find(item => item.thumbnail_url)?.thumbnail_url
            return (
              <Link to={`/category/${collection.category.slug}`} className={`home-promo-tile promo-tone-${index + 1}`} key={collection.category.id}>
                {image && <img src={image} alt={collection.category.name} loading="lazy" />}
                <span className="home-promo-shade" />
                <span className="home-promo-copy"><small>EXPLORE THE EDIT</small><strong>{collection.category.name}</strong><b>DISCOVER <span>→</span></b></span>
              </Link>
            )
          })}
          {collections.length === 0 && featured.slice(0, 2).map((item, index) => (
            <Link to={`/ornament/${item.id}`} className={`home-promo-tile promo-tone-${index + 1}`} key={item.id}>
              {item.thumbnail_url && <img src={item.thumbnail_url} alt={item.name} loading="lazy" />}
              <span className="home-promo-shade" />
              <span className="home-promo-copy"><small>SHREE OM SIGNATURE</small><strong>{item.name}</strong><b>DISCOVER <span>→</span></b></span>
            </Link>
          ))}
        </div>
      </section>

      <section className="home-editorial-section home-find-section">
        <div className="home-editorial-heading">
          <span>EXPLORE THE DETAILS</span>
          <h2>Find Your Perfect Match</h2>
          <p>Browse the pieces that feel like you.</p>
        </div>
        <div className="home-category-photo-grid">
          {cats.slice(0, 4).map(category => (
            <Link to={`/category/${category.slug}`} className="home-category-photo" key={category.id}>
              {categoryImage(category) ? <img src={categoryImage(category)} alt={category.name} loading="lazy" /> : <span className="home-category-initial">{category.name.slice(0, 1)}</span>}
              <span className="home-category-photo-label">{category.name}</span>
            </Link>
          ))}
        </div>
        {cats.length > 4 && <Link className="home-editorial-viewall" to="/search">EXPLORE ALL CATEGORIES <span>→</span></Link>}
      </section>

      <section className="home-editorial-section home-trending-section">
        <div className="home-editorial-heading home-editorial-heading-row">
          <div><span>THE DESIGNS EVERYONE LOVES</span><h2>Trending Now</h2><p>Explore beautiful pieces from our showcase.</p></div>
          <Link to="/search">VIEW ALL <span>→</span></Link>
        </div>
        {err ? (
          <div className="error-box">Could not load the collection. <button className="link-btn" onClick={() => window.location.reload()}>Retry</button></div>
        ) : loading ? <GridSkeleton count={4} /> : featured.length ? (
          <div className="home-masonry-collection" aria-label="Trending jewellery">
            <MasonryGrid items={(trendingItems.length ? trendingItems : featured).slice(0, 10)} />
          </div>
        ) : <div className="empty">New designs are being prepared. Please visit us again.</div>}
      </section>

      <section className="home-editorial-section home-occasion-section">
        <div className="home-editorial-heading">
          <span>CELEBRATE EVERY MOMENT</span>
          <h2>Shop by Occasion</h2>
          <p>Find a design for every chapter of your story.</p>
        </div>
        <div className="home-occasion-grid">
          {occasionSections.length ? occasionSections.slice(0, 6).map((occasion, index) => {
            const item = occasion.items[0]
            return (
              <Link to={"/search?occasion=" + encodeURIComponent(occasion.slug)} className={"home-occasion-card occasion-" + ((index % 4) + 1)} key={occasion.id}>
                {item?.thumbnail_url && <img src={item.thumbnail_url} alt={occasion.name} loading="lazy" />}
                <span className="home-occasion-overlay" />
                <span className="home-occasion-copy"><strong>{occasion.name}</strong><small>{occasion.description || "Explore the occasion edit"}</small></span>
              </Link>
            )
          }) : occasionCards.map((card, index) => (
            <Link to={"/ornament/" + card.item.id} className={"home-occasion-card occasion-" + (index + 1)} key={card.title}>
              <img src={card.item.thumbnail_url} alt={card.item.name} loading="lazy" />
              <span className="home-occasion-overlay" />
              <span className="home-occasion-copy"><strong>{card.title}</strong><small>{card.subtitle}</small></span>
            </Link>
          ))}
        </div>
      </section>

      <section className="home-editorial-section home-new-arrivals">
        <div className="home-new-arrivals-banner">
          <div><span>FRESH FROM OUR SHOWCASE</span><h2>New Arrivals</h2><p>New designs. Timeless feeling.</p><Link to="/search?sort=newest">EXPLORE NOW <b>→</b></Link></div>
          {featured[0]?.thumbnail_url && <img src={featured[0].thumbnail_url} alt="New jewellery designs" loading="lazy" />}
        </div>
        <div className="home-masonry-collection" aria-label="New arrivals">
          <MasonryGrid items={featured.slice(0, 10)} />
        </div>
      </section>

      <section className="home-editorial-section home-styling-feature">
        <div className="home-editorial-heading">
          <span>THE ART OF ADORNMENT</span>
          <h2>Styling, the Shree Om Way</h2>
          <p>Find inspiration in the details and discover a piece that feels uniquely yours.</p>
        </div>
        <Link to="/search" className="home-styling-card">
          {featured[1]?.thumbnail_url && <img src={featured[1].thumbnail_url} alt="Shree Om jewellery styling inspiration" loading="lazy" />}
          <span className="home-styling-overlay" />
          <span className="home-styling-caption"><small>STYLE NOTES</small><strong>Every detail tells a story.</strong><b>DISCOVER THE COLLECTION ↗</b></span>
        </Link>
      </section>

      {recent.length > 0 && (
        <section className="home-editorial-section home-recent-section">
          <div className="home-editorial-heading home-editorial-heading-row"><div><span>YOUR PERSONAL SHORTLIST</span><h2>Recently Viewed</h2></div></div>
          <div className="recent-strip">
            {recent.map(item => (
              <div key={item.id} className="recent-entry">
                <button type="button" className="recent-remove" aria-label={`Remove ${item.name} from recently viewed`} title="Remove from recently viewed" onClick={() => removeRecent(item.id)}>×</button>
                <Link to={`/ornament/${item.id}`} className="recent-item">
                  {item.thumbnail ? <img src={item.thumbnail} alt={item.name} loading="lazy" /> : <div className="card-fallback small" aria-hidden="true">SOJ</div>}
                  <span>{item.name}</span>
                </Link>
              </div>
            ))}
          </div>
        </section>
      )}

      <section className="home-rates home-editorial-rates" aria-labelledby="home-rates-title">
        <div className="home-rates-heading">
          <div><p className="eyebrow">A DAILY GUIDE</p><h2 id="home-rates-title">Today’s precious metal rates</h2></div>
          <Link to="/rates" aria-label="View rate history">HISTORY <span>→</span></Link>
        </div>
        <div className="home-rate-grid">
          <article className="home-rate-card home-rate-gold"><span className="home-rate-symbol">Au</span><div><span className="home-rate-label">GOLD</span><strong>{rates?.gold ? `₹${Math.round(Number(rates.gold.rate_value)).toLocaleString('en-IN')}` : 'Rate unavailable'}</strong><small>{rates?.gold ? `Per 10 grams · ${rates.gold.purity_reference || '22K'}` : 'Rate not updated'}</small></div></article>
          <article className="home-rate-card home-rate-silver"><span className="home-rate-symbol">Ag</span><div><span className="home-rate-label">SILVER</span><strong>{rates?.silver ? `₹${Math.round(Number(rates.silver.rate_value)).toLocaleString('en-IN')}` : 'Rate unavailable'}</strong><small>{rates?.silver ? 'Per 10 grams' : 'Rate not updated'}</small></div></article>
        </div>
        <p className="home-rate-note">{rateDate ? `Last updated ${rateDate}` : 'Rates will appear here when updated by the store.'} · Please confirm the latest rate in store.</p>
      </section>

      <section className="home-trust"><div><span>✦</span><strong>QUALITY CRAFTSMANSHIP</strong></div><div><span>✦</span><strong>PERSONAL IN-STORE SERVICE</strong></div><p>Crafted with care. Chosen to last.</p></section>
    </div>
  )
}
