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
      <section className="collection-intro collection-intro--category">
        <span className="collection-kicker">THE SHREE OM EDIT</span>
        <h1>{title}</h1>
        <p>Handpicked pieces, available to view in store.</p>
      </section>
      <nav className="collection-category-rail" aria-label="Jewellery categories">
        {cats.map((category) => (
          <Link
            key={category.id}
            to={`/category/${category.slug}`}
            className={`collection-category-chip ${category.slug === slug ? 'active' : ''}`}
          >
            {category.name}
          </Link>
        ))}
        <Link to="/search" className="collection-category-chip">All pieces</Link>
      </nav>
      <OrnamentExplorer category={slug} />
    </>
  )
}
