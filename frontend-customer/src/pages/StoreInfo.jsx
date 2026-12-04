import { useEffect, useState } from 'react'
import { useHomepageData } from '../context/HomepageDataContext.jsx'
import { normalizeWhatsAppNumber, shopWhatsAppLink } from '../lib/shop.js'

export default function StoreInfo() {
  const { data: homepage, loading, error } = useHomepageData()
  const shop = homepage.shopSettings

  useEffect(() => {
    document.title = 'Visit Our Store · Shree Om Jwellers'
  }, [])

  if (loading && !shop) return <div className="page-pad">Loading shop information…</div>
  if (!shop) return <div className="page-pad">{error || 'Store information is currently unavailable.'}</div>

  const showAddress = shop.address_enabled && shop.shop_address?.trim()
  const showMap = shop.map_enabled && shop.maps_url?.trim()
  const whatsappNumber = normalizeWhatsAppNumber(shop.whatsapp_number)
  const whatsappLink = shopWhatsAppLink(whatsappNumber, 'Hello! I have a question about your jewellery.')

  return (
    <div style={{ padding: '16px 16px 24px' }}>
      <div className="page-head" style={{ padding: 0, marginBottom: '16px' }}>
        <h2 style={{ margin: 0, fontFamily: 'var(--serif)' }}>Visit Our Store</h2>
        <p className="sub" style={{ marginTop: '4px' }}>
          All purchases are completed in person. We'd love to see you.
        </p>
      </div>

      {showAddress && (
        <div className="info-block">
          <h4>Address</h4>
          <p>Shree Om Jwellers</p>
          <p style={{ whiteSpace: 'pre-line' }}>{shop.shop_address}</p>
        </div>
      )}

      {showMap && (
        <div className="info-block">
          <h4>Location</h4>
          <a href={shop.maps_url} target="_blank" rel="noreferrer" className="call">Open directions in Maps ↗</a>
        </div>
      )}

      {!showAddress && !showMap && (
        <div className="info-block">
          <p>Store location details are currently unavailable. Please contact us for information.</p>
        </div>
      )}

      {shop.whatsapp_enabled === true && whatsappNumber && (
        <div className="quick-contact">
          <a className="whatsapp" href={whatsappLink} target="_blank" rel="noreferrer">WhatsApp</a>
        </div>
      )}
    </div>
  )
}
