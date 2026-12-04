import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'

const blank = {
  title: '',
  subtitle: '',
  button_text: 'Explore collection',
  button_link: '/search',
  display_order: 0,
  is_active: true,
}

export default function Banners() {
  const [items, setItems] = useState([])
  const [draft, setDraft] = useState(blank)
  const [newImage, setNewImage] = useState(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [busyId, setBusyId] = useState(null)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const fileRefs = useRef({})

  async function load() {
    setError('')
    try {
      setItems(await api.banners())
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  function changeItem(id, key, value) {
    setItems(current => current.map(item => item.id === id ? { ...item, [key]: value } : item))
  }

  async function create(e) {
    e.preventDefault()
    setError('')
    setSuccess('')
    if (items.length >= 5) {
      setError('You can manage up to five banners.')
      return
    }
    if (!newImage) {
      setError('Please choose a banner image before creating the slide.')
      return
    }
    setSaving(true)
    let created = null
    try {
      created = await api.createBanner({ ...draft, display_order: items.length })
      const uploaded = await api.uploadBannerImage(created.id, newImage)
      setItems(current => [...current, uploaded].sort((a, b) => a.display_order - b.display_order))
      setDraft(blank)
      setNewImage(null)
      e.target.reset()
      setSuccess('Banner created. It will appear on the customer homepage if enabled.')
    } catch (e) {
      if (created?.id) {
        try { await api.deleteBanner(created.id) } catch {}
      }
      setError(e.message)
    } finally {
      setSaving(false)
    }
  }

  async function save(item) {
    setBusyId(item.id)
    setError('')
    setSuccess('')
    try {
      const updated = await api.updateBanner(item.id, {
        title: item.title,
        subtitle: item.subtitle || null,
        button_text: item.button_text || null,
        button_link: item.button_link || null,
        display_order: item.display_order,
        is_active: item.is_active,
      })
      setItems(current => current.map(x => x.id === item.id ? updated : x))
      setSuccess('Banner settings saved.')
    } catch (e) {
      setError(e.message)
    } finally {
      setBusyId(null)
    }
  }

  async function upload(item, file) {
    if (!file) return
    setBusyId(item.id)
    setError('')
    setSuccess('')
    try {
      const updated = await api.uploadBannerImage(item.id, file)
      setItems(current => current.map(x => x.id === item.id ? updated : x))
      setSuccess('Banner image updated.')
    } catch (e) {
      setError(e.message)
    } finally {
      setBusyId(null)
      if (fileRefs.current[item.id]) fileRefs.current[item.id].value = ''
    }
  }

  async function move(item, direction) {
    const sorted = [...items].sort((a, b) => a.display_order - b.display_order)
    const index = sorted.findIndex(x => x.id === item.id)
    const target = index + direction
    if (target < 0 || target >= sorted.length) return
    const first = sorted[index]
    const second = sorted[target]
    setBusyId(item.id)
    setError('')
    try {
      const [a, b] = await Promise.all([
        api.updateBanner(first.id, { display_order: second.display_order }),
        api.updateBanner(second.id, { display_order: first.display_order }),
      ])
      setItems(current => current.map(x => x.id === a.id ? a : x.id === b.id ? b : x)
        .sort((x, y) => x.display_order - y.display_order))
      setSuccess('Banner order updated.')
    } catch (e) {
      setError(e.message)
      await load()
    } finally {
      setBusyId(null)
    }
  }

  async function remove(item) {
    if (!window.confirm(`Delete banner "${item.title}"? This also removes its uploaded image.`)) return
    setBusyId(item.id)
    setError('')
    try {
      await api.deleteBanner(item.id)
      const remaining = items.filter(x => x.id !== item.id)
      const normalized = []
      for (let index = 0; index < remaining.length; index += 1) {
        normalized.push(await api.updateBanner(remaining[index].id, { display_order: index }))
      }
      setItems(normalized)
      setSuccess('Banner deleted.')
    } catch (e) {
      setError(e.message)
    } finally {
      setBusyId(null)
    }
  }

  const sorted = [...items].sort((a, b) => a.display_order - b.display_order)

  return (
    <div className="page-pad">
      <Link to="/" className="back-btn">← Dashboard</Link>
      <h2 className="page-title">Homepage Banners</h2>
      <p className="banner-help">Manage up to five slides shown on the customer homepage. Each slide can have its own image, text and destination.</p>
      <div className="banner-count">{items.length} / 5 slides used</div>
      {success && <div className="msg-ok banner-message">{success}</div>}
      {error && <div className="msg-err banner-message">{error}</div>}

      {loading ? <div className="loading"><div className="spinner" />Loading banners…</div> : (
        <>
          {sorted.length === 0 && <div className="empty banner-empty">No homepage banners yet. Add your first slide below.</div>}
          <div className="banner-list">
            {sorted.map((item, index) => (
              <section className="form-card banner-card" key={item.id}>
                <div className="banner-card-top">
                  <strong>Slide {index + 1}</strong>
                  <span className={item.is_active ? 'banner-status on' : 'banner-status'}>{item.is_active ? 'Active' : 'Hidden'}</span>
                </div>
                <div className="banner-preview">
                  {item.image_url ? <img src={item.image_url} alt={item.title} /> : <div>No image uploaded</div>}
                  <div className="banner-preview-overlay">
                    <strong>{item.title}</strong>
                    {item.subtitle && <span>{item.subtitle}</span>}
                  </div>
                </div>
                <div className="field">
                  <label>Heading</label>
                  <input value={item.title} maxLength={150} onChange={e => changeItem(item.id, 'title', e.target.value)} />
                </div>
                <div className="field">
                  <label>Supporting text</label>
                  <textarea value={item.subtitle || ''} maxLength={300} onChange={e => changeItem(item.id, 'subtitle', e.target.value)} />
                </div>
                <div className="row">
                  <div className="field">
                    <label>Button text</label>
                    <input value={item.button_text || ''} maxLength={60} onChange={e => changeItem(item.id, 'button_text', e.target.value)} />
                  </div>
                  <div className="field">
                    <label>Button link</label>
                    <input value={item.button_link || ''} maxLength={500} onChange={e => changeItem(item.id, 'button_link', e.target.value)} placeholder="/search" />
                  </div>
                </div>
                <div className="banner-image-row">
                  <label className="btn-sm btn-ghost-sm banner-upload">
                    Change image
                    <input
                      ref={el => { fileRefs.current[item.id] = el }}
                      type="file"
                      accept="image/jpeg,image/png,image/webp"
                      onChange={e => upload(item, e.target.files?.[0])}
                    />
                  </label>
                  <small>JPG, PNG or WEBP · max 5 MB</small>
                </div>
                <div className="banner-controls">
                  <label className="banner-toggle">
                    <input type="checkbox" checked={item.is_active} onChange={e => changeItem(item.id, 'is_active', e.target.checked)} />
                    <span>Show on homepage</span>
                  </label>
                  <div className="banner-actions">
                    <button className="btn-sm btn-ghost-sm" type="button" disabled={index === 0 || busyId === item.id} onClick={() => move(item, -1)}>↑</button>
                    <button className="btn-sm btn-ghost-sm" type="button" disabled={index === sorted.length - 1 || busyId === item.id} onClick={() => move(item, 1)}>↓</button>
                    <button className="btn-sm btn-gold-sm" type="button" disabled={busyId === item.id} onClick={() => save(item)}>{busyId === item.id ? 'Saving…' : 'Save'}</button>
                    <button className="btn-sm btn-danger-sm" type="button" disabled={busyId === item.id} onClick={() => remove(item)}>Delete</button>
                  </div>
                </div>
              </section>
            ))}
          </div>

          {items.length < 5 && (
            <form className="form-card banner-create" onSubmit={create}>
              <h3>Add a homepage slide</h3>
              <div className="field">
                <label>Heading *</label>
                <input required maxLength={150} value={draft.title} onChange={e => setDraft(s => ({ ...s, title: e.target.value }))} placeholder="e.g. Celebrate every moment" />
              </div>
              <div className="field">
                <label>Supporting text</label>
                <textarea maxLength={300} value={draft.subtitle} onChange={e => setDraft(s => ({ ...s, subtitle: e.target.value }))} placeholder="A short line to appear over the image" />
              </div>
              <div className="row">
                <div className="field">
                  <label>Button text</label>
                  <input maxLength={60} value={draft.button_text} onChange={e => setDraft(s => ({ ...s, button_text: e.target.value }))} />
                </div>
                <div className="field">
                  <label>Button link</label>
                  <input maxLength={500} value={draft.button_link} onChange={e => setDraft(s => ({ ...s, button_link: e.target.value }))} placeholder="/search" />
                </div>
              </div>
              <div className="field">
                <label>Banner image * (JPG, PNG, WEBP · max 5 MB)</label>
                <input type="file" accept="image/jpeg,image/png,image/webp" required onChange={e => setNewImage(e.target.files?.[0] || null)} />
              </div>
              <button className="btn-primary" type="submit" disabled={saving}>{saving ? 'Uploading…' : 'Create banner'}</button>
            </form>
          )}
        </>
      )}
    </div>
  )
}
