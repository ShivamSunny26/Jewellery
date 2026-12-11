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

  return <section className="page recommendations-page">
    <header className="page-heading recommendations-heading">
      <div>
        <p className="eyebrow">MERCHANDISING</p>
        <h1>Recommendations</h1>
        <p>Choose what customers discover first, curate occasion collections and control individual products.</p>
      </div>
    </header>

    <nav className="recommendation-jump" aria-label="Recommendation settings sections">
      <a href="#trending-settings">Trending Now</a>
      <a href="#occasion-settings">Shop by Occasion</a>
      <a href="#product-rules">Product rules</a>
    </nav>

    {message && <p role="status" className="notice recommendation-notice">{message}</p>}

    <section className="panel recommendation-panel" id="trending-settings">
      <div className="recommendation-section-head">
        <div><span className="recommendation-step">01</span><div><p className="recommendation-kicker">CUSTOMER DISCOVERY</p><h2>Trending Now</h2></div></div>
        <span className={`recommendation-status ${config.is_enabled ? 'is-on' : 'is-off'}`}>{config.is_enabled ? 'Enabled' : 'Disabled'}</span>
      </div>
      <p className="recommendation-description">Decide how the homepage trending collection is selected and how many products it can show.</p>
      <div className="recommendation-mode-grid">
        <label className={`recommendation-mode ${config.selection_mode === 'automatic' ? 'selected' : ''}`}>
          <input type="radio" name="trending-mode" value="automatic" checked={config.selection_mode === 'automatic'} onChange={event => setConfig({ ...config, selection_mode: event.target.value })} />
          <span><strong>Automatic</strong><small>Rank products using customer activity.</small></span>
        </label>
        <label className={`recommendation-mode ${config.selection_mode === 'hybrid' ? 'selected' : ''}`}>
          <input type="radio" name="trending-mode" value="hybrid" checked={config.selection_mode === 'hybrid'} onChange={event => setConfig({ ...config, selection_mode: event.target.value })} />
          <span><strong>Hybrid</strong><small>Show pinned products first, then fill automatically.</small></span>
        </label>
        <label className={`recommendation-mode ${config.selection_mode === 'manual' ? 'selected' : ''}`}>
          <input type="radio" name="trending-mode" value="manual" checked={config.selection_mode === 'manual'} onChange={event => setConfig({ ...config, selection_mode: event.target.value })} />
          <span><strong>Manual</strong><small>Show only products pinned by you.</small></span>
        </label>
      </div>
      <div className="recommendation-fields">
        <label>Maximum products<input type="number" min="1" max="30" value={config.max_products} onChange={event => setConfig({ ...config, max_products: Number(event.target.value) })} /><small>Between 1 and 30 products.</small></label>
        <label>Minimum score<input type="number" min="0" step="0.1" value={config.min_score} onChange={event => setConfig({ ...config, min_score: Number(event.target.value) })} /><small>Products below this score are filtered out.</small></label>
      </div>
      <div className="recommendation-footer">
        <label className="recommendation-switch"><input type="checkbox" checked={config.is_enabled} onChange={event => setConfig({ ...config, is_enabled: event.target.checked })} /><span><strong>Show Trending Now</strong><small>Make this collection visible to customers.</small></span></label>
        <button className="primary-btn" disabled={busy} onClick={saveConfig}>{busy ? 'Saving…' : 'Save trending settings'}</button>
      </div>
      <details className="recommendation-details"><summary>How product ranking works</summary><p>View: 1 point · Wishlist add: 5 points · Enquiry: 8 points · Purchase: 10 points. Recent activity gradually loses influence. Purchase tracking will become active when checkout/order functionality exists.</p></details>
    </section>

    <section className="panel recommendation-panel" id="occasion-settings">
      <div className="recommendation-section-head">
        <div><span className="recommendation-step">02</span><div><p className="recommendation-kicker">CURATED COLLECTIONS</p><h2>Shop by Occasion</h2></div></div>
        <span className="recommendation-count">{occasions.length} {occasions.length === 1 ? 'occasion' : 'occasions'}</span>
      </div>
      <p className="recommendation-description">Create collections such as Wedding or Daily Wear, then choose which products belong in each one.</p>
      <div className="recommendation-create-row">
        <label className="recommendation-grow">New occasion<input value={newName} onChange={event => setNewName(event.target.value)} onKeyDown={event => event.key === 'Enter' && addOccasion()} placeholder="e.g. Wedding, Festive, Daily Wear" /></label>
        <button className="primary-btn" disabled={busy || !newName.trim()} onClick={addOccasion}>+ Add occasion</button>
      </div>
      {occasions.length > 0 ? <>
        <label className="recommendation-select-label">Choose an occasion<select value={occasionId} onChange={event => setOccasionId(event.target.value)}>{occasions.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
        {selectedOccasion && <>
          <div className="recommendation-occasion-title">
            <div><h3>{selectedOccasion.name}</h3><p>Manage visibility, selection mode and assigned products.</p></div>
            <label className="recommendation-inline-toggle"><input type="checkbox" checked={selectedOccasion.is_active} onChange={event => setOccasions(rows => rows.map(row => row.id === selectedOccasion.id ? { ...row, is_active: event.target.checked } : row))} /> Visible</label>
          </div>
          <div className="recommendation-fields">
            <label>Selection mode<select value={occasionConfig.selection_mode} onChange={event => setOccasionConfig({ ...occasionConfig, selection_mode: event.target.value })}><option value="hybrid">Hybrid — pinned + automatic</option><option value="automatic">Automatic — assigned products</option><option value="manual">Manual — pinned only</option></select><small>Manual mode displays only products pinned in Product rules.</small></label>
            <label>Maximum products<input type="number" min="1" max="30" value={occasionConfig.max_products} onChange={event => setOccasionConfig({ ...occasionConfig, max_products: Number(event.target.value) })} /><small>Maximum products in this occasion.</small></label>
          </div>
          <label className="recommendation-switch occasion-enable"><input type="checkbox" checked={occasionConfig.is_enabled} onChange={event => setOccasionConfig({ ...occasionConfig, is_enabled: event.target.checked })} /><span><strong>Enable recommendations</strong><small>Turn product recommendations for this occasion on or off.</small></span></label>
          <div className="recommendation-subsection-head"><div><h3>Assign products</h3><p>Select the products that are eligible for this occasion.</p></div><span>{assigned.length} selected</span></div>
          <div className="recommend-product-list recommendation-products">
            {products.length === 0 ? <p className="muted">No products found.</p> : products.map(product => <label className="recommend-product" key={product.id}><input type="checkbox" checked={assigned.includes(product.id)} onChange={() => setAssigned(old => old.includes(product.id) ? old.filter(id => id !== product.id) : [...old, product.id])} /><span>{product.name}<small>{product.category || 'Uncategorised'}{product.is_visible === false ? ' · Hidden from customers' : ''}</small></span></label>)}
          </div>
          <div className="recommendation-actions">
            <button className="btn-secondary" disabled={busy} onClick={saveProducts}>Save product assignments ({assigned.length})</button>
            <button className="primary-btn" disabled={busy} onClick={saveOccasionSettings}>{busy ? 'Saving…' : 'Save occasion settings'}</button>
          </div>
        </>}
      </> : <div className="recommendation-empty"><strong>No occasions created yet</strong><p>Add your first occasion above to start building a curated collection.</p></div>}
    </section>

    <section className="panel recommendation-panel" id="product-rules">
      <div className="recommendation-section-head">
        <div><span className="recommendation-step">03</span><div><p className="recommendation-kicker">FINE-GRAINED CONTROL</p><h2>Product rules</h2></div></div>
        <span className="recommendation-count">{overrides.length} saved</span>
      </div>
      <p className="recommendation-description">Pin products to prioritise them, or exclude products from a specific recommendation section.</p>
      <div className="recommendation-rule-form">
        <label>Section<select value={overrideSlot} onChange={event => setOverrideSlot(event.target.value)}><option value="trending">Trending Now</option>{occasions.map(item => <option key={item.id} value={'occasion:' + item.slug}>{item.name}</option>)}</select></label>
        <label>Product<select value={overrideProduct} onChange={event => setOverrideProduct(event.target.value)}><option value="">Choose a product</option>{products.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
        <label>Action<select value={overrideAction} onChange={event => setOverrideAction(event.target.value)}><option value="pin">Pin to top</option><option value="exclude">Exclude</option></select></label>
        <button className="primary-btn" disabled={busy || !overrideProduct} onClick={saveOverride}>Add rule</button>
      </div>
      <div className="recommendation-subsection-head saved-rules-head"><div><h3>Saved rules</h3><p>Rules currently applied to recommendation sections.</p></div></div>
      {overrides.length === 0 ? <div className="recommendation-empty compact"><p>No product rules yet. Add a rule above to pin or exclude a product.</p></div> : <div className="recommendation-saved-rules">
        {overrides.map(rule => <div className="recommendation-rule" key={rule.id}><span className={`recommendation-rule-icon ${rule.action === 'pin' ? 'pin' : 'exclude'}`}>{rule.action === 'pin' ? '↑' : '−'}</span><div className="recommendation-rule-info"><strong>{rule.ornament_name}</strong><small>{rule.slot_key === 'trending' ? 'Trending Now' : occasions.find(item => 'occasion:' + item.slug === rule.slot_key)?.name || rule.slot_key} · {rule.action === 'pin' ? 'Pinned first' : 'Excluded'} · Priority {rule.priority}</small></div><button type="button" className="link-btn" disabled={busy} onClick={() => removeOverride(rule.id)}>Remove</button></div>)}
      </div>}
    </section>
  </section>
}
