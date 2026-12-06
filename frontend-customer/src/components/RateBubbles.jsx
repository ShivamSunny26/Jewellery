import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useHomepageData } from '../context/HomepageDataContext.jsx'

function formatTime(iso) {
  if (!iso) return '—'
  const d = new Date(iso)
  return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short' }) +
    ', ' + d.toLocaleTimeString('en-IN', { hour: 'numeric', minute: '2-digit' })
}

const per10Grams = (value) => Number(value) * 10
const formatRate = (value) => `₹${Math.round(per10Grams(value)).toLocaleString('en-IN')}`

function BubbleCard({ title, data }) {
  if (!data) {
    return (
      <div className="bubble-card">
        <h4>{title}</h4>
        <div className="rrow"><span className="k">Rate</span><span>Not set yet</span></div>
      </div>
    )
  }
  return (
    <div className="bubble-card">
      <h4>{title}</h4>
      <div className="rrow"><span className="k">Rate</span><span>{formatRate(data.rate_value)}</span></div>
      <div className="rrow"><span className="k">Unit</span><span>Per 10 grams</span></div>
      {data.purity_reference && (
        <div className="rrow"><span className="k">Purity</span><span>{data.purity_reference}</span></div>
      )}
      <div className="upd">Updated: {formatTime(data.updated_at)}</div>
      <Link to="/rates" className="rate-more">View rate chart →</Link>
    </div>
  )
}

export default function RateBubbles() {
  const { data: homepage } = useHomepageData()
  const rates = homepage.rates
  const [open, setOpen] = useState(null)

  return (
    <div className="bubbles">
      {open === 'gold' && <BubbleCard title="Gold Rate" data={rates?.gold} />}
      {open === 'silver' && <BubbleCard title="Silver Rate" data={rates?.silver} />}
      <button
        className={`bubble gold ${open === 'gold' ? 'active' : ''}`}
        aria-label="Gold rate per 10 grams"
        onClick={() => setOpen(open === 'gold' ? null : 'gold')}
      >
        <small>Gold · 10g</small>
        {rates?.gold ? formatRate(rates.gold.rate_value) : '₹--'}
      </button>
      <button
        className={`bubble silver ${open === 'silver' ? 'active' : ''}`}
        aria-label="Silver rate per 10 grams"
        onClick={() => setOpen(open === 'silver' ? null : 'silver')}
      >
        <small>Silver · 10g</small>
        {rates?.silver ? formatRate(rates.silver.rate_value) : '₹--'}
      </button>
    </div>
  )
}
