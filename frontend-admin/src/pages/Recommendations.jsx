import { useEffect, useState } from 'react'
import { api } from '../api.js'

const defaults = { selection_mode: 'hybrid', is_enabled: true, max_products: 8, min_score: 0 }

export default function Recommendations() {
  const [config, setConfig] = useState(defaults)
  const [occasions, setOccasions] = useState([])
  const [products, setProducts] = useState([])
  const [occasionId, setOccasionId] = useState('')
  const [assigned, setAssigned] = useState([])
  const [newName, setNewName] = useState('')
  const [overrideProduct, setOverrideProduct] = useState('')
  const [overrideAction, setOverrideAction] = useState('pin')
  const [overrideSlot, setOverrideSlot] = useState('trending')
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)

  async function load() {
    const results = await Promise.all([api.recommendationConfigs(), api.adminOccasions(), api.ornaments()])
    const saved = results[0].find(item => item.slot_key === 'trending')
    if (saved) setConfig({ selection_mode: saved.selection_mode, is_enabled: saved.is_enabled, max_products: saved.max_products, min_score: Number(saved.min_score) })
    setOccasions(results[1]); setProducts(results[2])
    if (!occasionId && results[1].length) setOccasionId(String(results[1][0].id))
  }
  useEffect(() => { load().catch(error => setMessage(error.message)) }, [])
  useEffect(() => {
    const selected = occasions.find(item => String(item.id) === occasionId)
    if (!selected) return
    api.occasionProducts(selected.slug, 30).then(result => setAssigned((result.items || []).map(item => item.id))).catch(() => setAssigned([]))
  }, [occasionId, occasions])

  async function saveConfig() {
    setBusy(true); setMessage('')
    try { await api.saveRecommendationConfig('trending', config); setMessage('Trending settings saved.') }
    catch (error) { setMessage(error.message) } finally { setBusy(false) }
  }
  async function addOccasion() {
    if (!newName.trim()) return
    setBusy(true); setMessage('')
    try { await api.createOccasion({ name: newName.trim(), is_active: true, display_order: occasions.length + 1 }); setNewName(''); await load(); setMessage('Occasion created.') }
    catch (error) { setMessage(error.message) } finally { setBusy(false) }
  }
  async function saveProducts() {
    setBusy(true); setMessage('')
    try { await api.assignOccasionProducts(Number(occasionId), assigned); setMessage('Occasion collection saved.') }
    catch (error) { setMessage(error.message) } finally { setBusy(false) }
  }
  async function saveOverride() {
    if (!overrideProduct) return
    setBusy(true); setMessage('')
    try { await api.createRecommendationOverride({ slot_key: overrideSlot, ornament_id: Number(overrideProduct), action: overrideAction, priority: 10 }); setMessage('Product rule saved.') }
    catch (error) { setMessage(error.message) } finally { setBusy(false) }
  }

  return <section className="page">
    <header className="page-heading"><div><p className="eyebrow">MERCHANDISING CONTROL</p><h1>Recommendations</h1><p>Control Trending Now and Shop by Occasion.</p></div></header>
    {message && <p role="status" className="notice">{message}</p>}
    <section className="panel">
      <h2>Trending Now</h2>
      <p>Hybrid mode places pinned products first, then fills the remaining slots using customer activity.</p>
      <div className="form-grid">
        <label>Selection mode<select value={config.selection_mode} onChange={event => setConfig({ ...config, selection_mode: event.target.value })}><option value="hybrid">Hybrid</option><option value="automatic">Automatic</option><option value="manual">Manual (pinned only)</option></select></label>
        <label>Maximum products<input type="number" min="1" max="30" value={config.max_products} onChange={event => setConfig({ ...config, max_products: Number(event.target.value) })} /></label>
        <label>Minimum score<input type="number" min="0" step="0.1" value={config.min_score} onChange={event => setConfig({ ...config, min_score: Number(event.target.value) })} /></label>
      </div>
      <label className="check-row"><input type="checkbox" checked={config.is_enabled} onChange={event => setConfig({ ...config, is_enabled: event.target.checked })} /> Enable Trending Now</label>
      <button className="primary-btn" disabled={busy} onClick={saveConfig}>Save trending settings</button>
      <p className="muted">Ranking weights: view 1, wishlist 5, enquiry 8, purchase 10. Recent activity is weighted more heavily. Purchase tracking activates when an order workflow exists.</p>
    </section>
    <section className="panel">
      <h2>Shop by Occasion</h2>
      <div className="inline-form"><input value={newName} onChange={event => setNewName(event.target.value)} placeholder="Add occasion, e.g. Wedding" /><button className="primary-btn" disabled={busy || !newName.trim()} onClick={addOccasion}>Add occasion</button></div>
      <label>Occasion<select value={occasionId} onChange={event => setOccasionId(event.target.value)}><option value="">Choose occasion</option>{occasions.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
      {occasionId && <><div className="recommend-product-list">{products.map(product => <label className="recommend-product" key={product.id}><input type="checkbox" checked={assigned.includes(product.id)} onChange={() => setAssigned(old => old.includes(product.id) ? old.filter(id => id !== product.id) : [...old, product.id])} /><span>{product.name}</span><small>{product.category}</small></label>)}</div><button className="primary-btn" disabled={busy} onClick={saveProducts}>Save occasion products ({assigned.length})</button></>}
    </section>
    <section className="panel">
      <h2>Pin or exclude products</h2>
      <div className="form-grid">
        <label>Section<select value={overrideSlot} onChange={event => setOverrideSlot(event.target.value)}><option value="trending">Trending Now</option>{occasions.map(item => <option key={item.id} value={'occasion:' + item.slug}>{item.name}</option>)}</select></label>
        <label>Product<select value={overrideProduct} onChange={event => setOverrideProduct(event.target.value)}><option value="">Choose product</option>{products.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
        <label>Rule<select value={overrideAction} onChange={event => setOverrideAction(event.target.value)}><option value="pin">Pin first</option><option value="exclude">Exclude</option></select></label>
      </div>
      <button className="primary-btn" disabled={busy || !overrideProduct} onClick={saveOverride}>Save product rule</button>
    </section>
  </section>
}