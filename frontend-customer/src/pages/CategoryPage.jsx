import { useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useHomepageData } from '../context/HomepageDataContext.jsx'
import OrnamentExplorer from '../components/OrnamentExplorer.jsx'

export default function CategoryPage() {
  const { slug } = useParams()
  const { data: homepage } = useHomepageData()
  const cats = homepage.categories
  const match = cats.find((category) => category.slug === slug)
  const title = match ? match.name : slug.replace(/-/g, ' ')

  useEffect(() => {
    document.title = `${title || 'Collection'} · Shree Om Jwellers`
  }, [title])

  return (
    <>
      <div className="page-head">
        <h2>{title}</h2>
        <p className="sub">Handpicked pieces, available to view in store.</p>
      </div>
      <div className="chips">
        {cats.map((c) => (
          <Link
            key={c.id}
            to={`/category/${c.slug}`}
            className={`chip ${c.slug === slug ? 'active' : ''}`}
          >
            {c.name}
          </Link>
        ))}
        <Link to="/search" className="chip">All</Link>
      </div>
      <OrnamentExplorer category={slug} />
    </>
  )
}
