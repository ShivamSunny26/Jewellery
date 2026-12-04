import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { api } from '../api.js'
import { useHomepageData } from '../context/HomepageDataContext.jsx'
import ModelViewer3D from '../components/ModelViewer3D.jsx'
import { DetailSkeleton } from '../components/Skeletons.jsx'
import { useToast } from '../components/Toasts.jsx'
import { pushRecent, useWishlist } from '../lib/store.js'
import { telLink, normalizeWhatsAppNumber, shopWhatsAppLink } from '../lib/shop.js'

export default function OrnamentDetail() {
  const { id } = useParams()
  const toast = useToast()
  const wishlist = useWishlist()
  const [o, setO] = useState(null)
  const { data: homepage } = useHomepageData()
  const shop = homepage.shopSettings
  const [err, setErr] = useState(null)
  const [loading, setLoading] = useState(true)
  const [copied, setCopied] = useState(false)

  useEffect(() => {
    let cancelled = false
    setLoading(true)
    setErr(null)
    setO(null)
    api.ornament(id)
      .then((ornament) => {
        if (cancelled) return
        setO(ornament)
        document.title = `${ornament.name} · Shree Om Jwellers`
        pushRecent({
          id: ornament.id,
          name: ornament.name,
          purity: ornament.purity,
          thumbnail: ornament.photos[0] || null
        })
      })
      .catch((e) => {
        if (!cancelled) setErr(e.message)
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })
    return () => { cancelled = true }
  }, [id])

  if (loading) return <DetailSkeleton />
  if (err || !o) {
    return (
      <div className="notfound">
        <div className="nf-code">404</div>
        <h2>Piece not found</h2>
        <p className="sub">It may have been sold or hidden from the catalogue.</p>
        <div className="cta-row">
          <Link to="/search" className="btn-gold">Browse Collection</Link>
          <Link to="/" className="btn-visit">Go Home</Link>
        </div>
      </div>
    )
  }

  const wished = wishlist.has(o.id)
  const shareUrl = `${window.location.origin}/ornament/${o.id}`
  const shareTitle = `${o.name} — Shree Om Jwellers`
  const waText = `Hello! I'm interested in "${o.name}" (${o.purity || 'gold'}, ${o.approx_weight_grams ? `${o.approx_weight_grams}g` : 'weight not specified'}). Is it available to view in store?`
  const waNumber = normalizeWhatsAppNumber(shop?.whatsapp_number)
  const canWhatsApp = shop?.whatsapp_enabled === true && Boolean(waNumber)
  const waLink = shopWhatsAppLink(waNumber, waText)

  function toggleWishlist() {
    const added = wishlist.toggle({
      id: o.id,
      name: o.name,
      category: o.category,
      purity: o.purity,
      approx_weight_grams: o.approx_weight_grams,
      thumbnail_url: o.photos[0] || null
    })
    toast?.push(added ? 'Saved to wishlist' : 'Removed from wishlist')
  }

  async function onShare() {
    if (navigator.share) {
      try {
        await navigator.share({ title: o.name, text: shareTitle, url: shareUrl })
        return
      } catch { return }
    }
    copyLink()
  }

  async function copyLink() {
    try {
      await navigator.clipboard.writeText(shareUrl)
      setCopied(true)
      toast?.push('Link copied')
      setTimeout(() => setCopied(false), 2000)
    } catch {
      toast?.push('Could not copy the link', 'error')
    }
  }

  return (
    <div className="ornament-detail-page">
      <section className="ornament-detail-hero">
        <ModelViewer3D modelUrl={o.model_url} photos={o.photos || []} name={o.name} />
        <div className="ornament-detail-toolbar">
          <Link to="/search" className="detail-icon-control" aria-label="Back to collection">‹</Link>
          <div className="detail-toolbar-actions">
            <button className={`detail-icon-control ${wished ? 'is-saved' : ''}`} onClick={toggleWishlist} aria-label={wished ? 'Remove from wishlist' : 'Save to wishlist'} aria-pressed={wished}>
              {wished ? '♥' : '♡'}
            </button>
            <button className="detail-icon-control" onClick={onShare} aria-label="Share this ornament">↗</button>
          </div>
        </div>
        {o.model_url && <span className="detail-3d-label">INTERACTIVE 3D VIEW</span>}
      </section>

      <section className="ornament-detail-panel">
        <div className="detail-panel-handle" />
        <div className="detail-panel-content">
          <div className="detail-breadcrumbs">
            <Link to="/search">COLLECTION</Link><span>/</span><Link to={`/search?q=${encodeURIComponent(o.category || '')}`}>{o.category || 'JEWELLERY'}</Link>
          </div>
          <p className="detail-eyebrow">SHREE OM JWELLERS · CRAFTED TO BE TREASURED</p>
          <h1>{o.name}</h1>
          {o.category && <p className="detail-category">{o.category}</p>}

          <div className="detail-spec-grid">
            {o.approx_weight_grams != null && (
              <div className="detail-spec-card">
                <span className="detail-spec-icon">⚖</span>
                <span className="detail-spec-label">APPROX. WEIGHT</span>
                <strong>{o.approx_weight_grams} g</strong>
              </div>
            )}
            {o.purity && (
              <div className="detail-spec-card">
                <span className="detail-spec-icon">✧</span>
                <span className="detail-spec-label">PURITY / CARAT</span>
                <strong>{o.purity}</strong>
              </div>
            )}
          </div>

          {o.description && (
            <div className="detail-description-block">
              <h2>About this piece</h2>
              <p>{o.description}</p>
            </div>
          )}
          {o.making_charge_note && (
            <div className="making-note">{o.making_charge_note}</div>
          )}

          <div className="detail-enquiry-note">
            <span>✦</span>
            <p>Interested in this design? Contact us for availability and in-store assistance.</p>
          </div>

          <div className="detail-secondary-actions">
            <button className="detail-secondary-btn" onClick={toggleWishlist}>{wished ? '♥ Saved to Wishlist' : '♡ Save to Wishlist'}</button>
            <button className="detail-secondary-btn" onClick={copyLink}>{copied ? 'Link Copied ✓' : 'Copy Product Link'}</button>
            <a className="detail-secondary-btn" href={telLink()}>Call Store</a>
          </div>
        </div>
      </section>

      <div className="detail-sticky-actions">
        {canWhatsApp && <a className="detail-whatsapp-btn" href={waLink} target="_blank" rel="noreferrer">WhatsApp Enquiry</a>}
        <Link className="detail-enquire-btn" to={`/enquire?ornament=${o.id}`}>Enquire About This Piece <span>→</span></Link>
      </div>
    </div>
  )
}
