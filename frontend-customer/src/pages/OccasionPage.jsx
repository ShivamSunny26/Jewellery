import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api } from '../api.js'
import MasonryGrid from '../components/MasonryGrid.jsx'

export default function OccasionPage() {
  const { slug } = useParams()
  const [occasion, setOccasion] = useState(null)
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  useEffect(() => {
    let active = true
    setLoading(true); setError('')
    Promise.all([api.occasions(), api.occasionProducts(slug, 30)]).then(([list, result]) => {
      if (!active) return
      setOccasion((list || []).find(item => item.slug === slug) || { name: slug.replace(/-/g, ' ') })
      setItems(result.items || [])
    }).catch(err => { if (active) setError(err.message || 'Could not load this occasion') })
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [slug])
  return <section className="home-editorial-section" style={{ padding: '24px 16px', minHeight: '65vh' }}>
    <Link to="/" className="home-editorial-viewall">← BACK TO HOME</Link>
    <div className="home-editorial-heading"><span>CURATED FOR THE MOMENT</span><h1>{occasion?.name || 'Occasion collection'}</h1><p>{occasion?.description || 'Explore jewellery selected for this occasion.'}</p></div>
    {loading ? <p>Loading collection…</p> : error ? <p role="alert">{error}</p> : items.length ? <MasonryGrid items={items} /> : <p>No products have been assigned to this occasion yet.</p>}
  </section>
}