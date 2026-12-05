import { useEffect, useRef, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { useHomepageData } from '../context/HomepageDataContext.jsx'
import OrnamentExplorer from '../components/OrnamentExplorer.jsx'

export default function SearchPage() {
  const [params, setParams] = useSearchParams()
  const { data: homepage } = useHomepageData()
  const categories = homepage.categories || []
  const q = params.get('q') || ''
  const [text, setText] = useState(q)
  const inputRef = useRef(null)

  useEffect(() => {
    setText(q)
  }, [q])

  useEffect(() => {
    document.title = `${q ? `Search: ${q}` : 'Search'} · Shree Om Jwellers`
  }, [q])

  const submit = (value) => {
    const next = value.trim()
    setParams(next ? { q: next } : {})
  }

  return (
    <>
      <section className="collection-intro">
        <span className="collection-kicker">THE SHREE OM EDIT</span>
        <h1>Discover the Collection</h1>
        <p>A closer look at pieces made to be treasured.</p>
      </section>

      <form
        className="search-form collection-search-form"
        onSubmit={(e) => {
          e.preventDefault()
          submit(text)
        }}
      >
        <input
          ref={inputRef}
          className="search-input"
          type="search"
          value={text}
          placeholder="Try “gold ring”, “22K”…"
          aria-label="Search ornaments"
          maxLength={60}
          onChange={(e) => setText(e.target.value)}
        />
        <button className="btn-gold" type="submit">Search</button>
      </form>

      <nav className="collection-category-rail" aria-label="Jewellery categories">
        <Link to="/search" className={`collection-category-chip ${!q ? 'active' : ''}`}>All pieces</Link>
        {categories.map(category => (
          <Link key={category.id} to={`/category/${category.slug}`} className="collection-category-chip">
            {category.name}
          </Link>
        ))}
        {q && <button type="button" className="collection-category-chip" onClick={() => { setText(''); submit('') }}>Clear ×</button>}
      </nav>

      <OrnamentExplorer q={q || undefined} />
    </>
  )
}
