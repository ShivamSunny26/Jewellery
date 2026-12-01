import { useEffect, useState } from 'react'
import { api } from '../api.js'

export default function StoreInfo() {
  const [shop, setShop] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    document.title = 'Visit Our Store · Shree Om Jwellers'
    api.shopSettings().then(setShop).catch(e => setError(e.message))
  }, [])

  if (!shop) return <div className="page-pad">{error || 'Loading shop information…'}</div>

  const showAddress = shop.address_enabled && shop.shop_address?.trim()
  const showMap = shop.map_enabled && shop.maps_url?.trim()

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

      {shop.whatsapp_enabled && shop.whatsapp_number && (
        <div className="quick-contact">
          <a className="whatsapp" href={`https://wa.me/${shop.whatsapp_number.replace(/\D/g, '')}`} target="_blank" rel="noreferrer">WhatsApp</a>
        </div>
      )}
    </div>
  )
}
