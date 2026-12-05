import OrnamentCard from './OrnamentCard.jsx'

export default function MasonryGrid({ items = [] }) {
  const columns = [
    items.filter((_, index) => index % 2 === 0),
    items.filter((_, index) => index % 2 === 1)
  ]

  return (
    <div className="masonry-grid" aria-label="Jewellery collection">
      {columns.map((column, columnIndex) => (
        <div className="masonry-column" key={columnIndex}>
          {column.map((item, itemIndex) => {
            const originalIndex = itemIndex * 2 + columnIndex
            const isTall = originalIndex % 4 === 0 || originalIndex % 4 === 3
            return (
              <OrnamentCard
                key={item.id}
                o={item}
                masonrySize={isTall ? 'tall' : 'short'}
              />
            )
          })}
        </div>
      ))}
    </div>
  )
}
