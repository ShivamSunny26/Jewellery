import { useEffect, useMemo, useState } from 'react'
import { api } from '../api.js'

const defaults = { selection_mode: 'hybrid', is_enabled: true, max_products: 8, min_score: 0 }

function configFromRow(row, fallback = defaults) {
  return row ? {
    selection_mode: row.selection_mode || fallback.selection_mode,
    is_enabled: row.is_enabled ?? fallback.is_enabled,
    max_products: Number(row.max_products || fallback.max_products),
    min_score: Number(row.min_score ?? fallback.min_score)
  } : { ...fallback }
}

export default function Recommendations() {
  const [config, setConfig] = useState(defaults)
  const [occasionConfig, setOccasionConfig] = useState(defaults)
  const [occasions, setOccasions] = useState([])
  const [products, setProducts] = useState([])
  const [occasionId, setOccasionId] = useState('')
  const [assigned, setAssigned] = useState([])
  const [newName, setNewName] = useState('')
  const [overrideProduct, setOverrideProduct] = useState('')
  const [overrideAction, setOverrideAction] = useState('pin')
  const [overrideSlot, setOverrideSlot] = useState('trending')
  const [overrides, setOverrides] = useState([])
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)

  const selectedOccasion = useMemo(
    () => occasions.find(item => String(item.id) === occasionId),
    [occasions, occasionId]
  )

  async function refreshOverrides() {
    const rows = await api.recommendationOverrides()
    setOverrides(rows || [])
  }

  async function load() {
    const [configs, occasionRows, productRows, overrideRows] = await Promise.all([
      api.recommendationConfigs(), api.adminOccasions(), api.ornaments(), api.recommendationOverrides()
    ])
    const trendingRow = configs.find(item => item.slot_key === 'trending')
    setConfig(configFromRow(trendingRow))
    setOccasions(occasionRows || [])
    setProducts(productRows || [])
    setOverrides(overrideRows || [])
    if (!occasionId && occasionRows?.length) setOccasionId(String(occasionRows[0].id))
  }

  useEffect(() => { load().catch(error => setMessage(error.message)) }, [])

  useEffect(() => {
    if (!selectedOccasion) {
      setAssigned([])
      return
    }
    let active = true
    Promise.all([
      api.assignedOccasionProducts(selectedOccasion.id),
      api.recommendationConfigs()
    ]).then(([assignment, configs]) => {
      if (!active) return
      setAssigned(assignment.ornament_ids || [])
      const globalRow = configs.find(item => item.slot_key === 'occasions')
      const localRow = configs.find(item => item.slot_key === 'occasion:' + selectedOccasion.slug)
      setOccasionConfig(configFromRow(localRow, configFromRow(globalRow)))
    }).catch(error => {
      if (active) setMessage(error.message || 'Could not load occasion settings.')
    })
    return () => { active = false }
  }, [selectedOccasion?.id, selectedOccasion?.slug])

  async function saveConfig() {
    setBusy(true); setMessage('')
    try {
      await api.saveRecommendationConfig('trending', config)
      setMessage('Trending settings saved.')
    } catch (error) { setMessage(error.message) } finally { setBusy(false) }
  }

  async function addOccasion() {
    if (!newName.trim()) return
    setBusy(true); setMessage('')
    try {
      const created = await api.createOccasion({
        name: newName.trim(), is_active: true, display_order: occasions.length + 1
      })
      setNewName('')
      await load()
      setOccasionId(String(created.id))
      setMessage('Occasion created. Configure its collection and display mode below.')
    } catch (error) { setMessage(error.message) } finally { setBusy(false) }
  }

  async function saveOccasionSettings() {
    if (!selectedOccasion) return
    setBusy(true); setMessage('')
    try {
      await api.updateOccasion(selectedOccasion.id, {
        name: selectedOccasion.name,
        description: selectedOccasion.description || null,
        display_order: selectedOccasion.display_order || 0,
        is_active: selectedOccasion.is_active
      })
      await api.saveRecommendationConfig('occasion:' + selectedOccasion.slug, occasionConfig)
      await load()
      setMessage('Occasion settings saved.')
    } catch (error) { setMessage(error.message) } finally { setBusy(false) }
  }

  async function saveProducts() {
    if (!selectedOccasion) return
    setBusy(true); setMessage('')
    try {
      await api.assignOccasionProducts(Number(occasionId), assigned)
      setMessage('Occasion assignments saved.')
    } catch (error) { setMessage(error.message) } finally { setBusy(false) }
  }

  async function saveOverride() {
    if (!overrideProduct) return
    setBusy(true); setMessage('')
    try {
      await api.createRecommendationOverride({
        slot_key: overrideSlot, ornament_id: Number(overrideProduct),
        action: overrideAction, priority: 10
      })
      await refreshOverrides()
      setMessage('Product rule saved.')
    } catch (error) { setMessage(error.message) } finally { setBusy(false) }
  }

  async function removeOverride(id) {
    setBusy(true); setMessage('')
    try {
      await api.deleteRecommendationOverride(id)
      await refreshOverrides()
      setMessage('Product rule removed.')
    } catch (error) { setMessage(error.message) } finally { setBusy(false) }
  }

  return <section className="page">
    <header className="page-heading"><div><p className="eyebrow">MERCHANDISING CONTROL</p><h1>Recommendations</h1><p>Control customer discovery, curated occasions and product-level overrides.</p></div></header>
    {message && <p role="status" className="notice">{message}</p>}

    <section className="panel">
      <h2>Trending Now</h2>
      <p>Hybrid puts pinned products first, then fills remaining places using recent customer activity. Manual shows pinned products only.</p>
      <div className="form-grid">
        <label>Selection mode<select value={config.selection_mode} onChange={event => setConfig({ ...config, selection_mode: event.target.value })}><option value="hybrid">Hybrid</option><option value="automatic">Automatic</option><option value="manual">Manual (pinned only)</option></select></label>
        <label>Maximum products<input type="number" min="1" max="30" value={config.max_products} onChange={event => setConfig({ ...config, max_products: Number(event.target.value) })} /></label>
        <label>Minimum score<input type="number" min="0" step="0.1" value={config.min_score} onChange={event => setConfig({ ...config, min_score: Number(event.target.value) })} /></label>
      </div>
      <label className="check-row"><input type="checkbox" checked={config.is_enabled} onChange={event => setConfig({ ...config, is_enabled: event.target.checked })} /> Enable Trending Now</label>
      <button className="primary-btn" disabled={busy} onClick={saveConfig}>Save trending settings</button>
      <p className="muted">Ranking weights: view 1, wishlist add 5, enquiry 8, purchase 10. Recent activity decays over time. Purchase tracking remains inactive until checkout/order functionality exists.</p>
    </section>

    <section className="panel">
      <h2>Shop by Occasion</h2>
      <div className="inline-form"><input value={newName} onChange={event => setNewName(event.target.value)} placeholder="Add occasion, e.g. Wedding" /><button className="primary-btn" disabled={busy || !newName.trim()} onClick={addOccasion}>Add occasion</button></div>
      <label>Occasion<select value={occasionId} onChange={event => setOccasionId(event.target.value)}><option value="">Choose occasion</option>{occasions.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
      {selectedOccasion && <>
        <label className="check-row"><input type="checkbox" checked={selectedOccasion.is_active} onChange={event => setOccasions(rows => rows.map(row => row.id === selectedOccasion.id ? { ...row, is_active: event.target.checked } : row))} /> Show this occasion to customers</label>
        <div className="form-grid">
          <label>Occasion selection mode<select value={occasionConfig.selection_mode} onChange={event => setOccasionConfig({ ...occasionConfig, selection_mode: event.target.value })}><option value="hybrid">Hybrid</option><option value="automatic">Automatic (assigned products)</option><option value="manual">Manual (pinned products only)</option></select></label>
          <label>Maximum products<input type="number" min="1" max="30" value={occasionConfig.max_products} onChange={event => setOccasionConfig({ ...occasionConfig, max_products: Number(event.target.value) })} /></label>
        </div>
        <label className="check-row"><input type="checkbox" checked={occasionConfig.is_enabled} onChange={event => setOccasionConfig({ ...occasionConfig, is_enabled: event.target.checked })} /> Enable recommendations for this occasion</label>
        <button className="primary-btn" disabled={busy} onClick={saveOccasionSettings}>Save occasion settings</button>
        <p className="muted">Assign products below. In Manual mode, also add a “Pin first” rule in the product rules section; unpinned assignments will not appear.</p>
        <div className="recommend-product-list">{products.map(product => <label className="recommend-product" key={product.id}><input type="checkbox" checked={assigned.includes(product.id)} onChange={() => setAssigned(old => old.includes(product.id) ? old.filter(id => id !== product.id) : [...old, product.id])} /><span>{product.name}</span><small>{product.category}{product.is_visible === false ? ' · Hidden' : ''}</small></label>)}</div>
        <button className="primary-btn" disabled={busy} onClick={saveProducts}>Save assigned products ({assigned.length})</button>
      </>}
    </section>

    <section className="panel">
      <h2>Product rules</h2>
      <p>Pin a product to keep it at the top, or exclude it from a section. Rules are scoped to Trending Now or one specific occasion.</p>
      <div className="form-grid">
        <label>Section<select value={overrideSlot} onChange={event => setOverrideSlot(event.target.value)}><option value="trending">Trending Now</option>{occasions.map(item => <option key={item.id} value={'occasion:' + item.slug}>{item.name}</option>)}</select></label>
        <label>Product<select value={overrideProduct} onChange={event => setOverrideProduct(event.target.value)}><option value="">Choose product</option>{products.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
        <label>Rule<select value={overrideAction} onChange={event => setOverrideAction(event.target.value)}><option value="pin">Pin first</option><option value="exclude">Exclude</option></select></label>
      </div>
      <button className="primary-btn" disabled={busy || !overrideProduct} onClick={saveOverride}>Save product rule</button>
      <h3>Saved rules</h3>
      {overrides.length === 0 ? <p className="muted">No product rules configured.</p> : <div className="recommend-product-list">
        {overrides.map(rule => <div className="recommend-product" key={rule.id}><span>{rule.ornament_name}</span><small>{rule.slot_key} · {rule.action} · priority {rule.priority}</small><button type="button" className="link-btn" disabled={busy} onClick={() => removeOverride(rule.id)}>Remove</button></div>)}
      </div>}
    </section>
  </section>
}
