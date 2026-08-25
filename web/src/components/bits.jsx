export function SentimentBadge({ label }) {
  return <span className={`badge ${label}`}>{label}</span>
}

export function CosineGauge({ value, max = 1 }) {
  const pct = Math.min(100, (value / max) * 100)
  return (
    <div className="cos-row">
      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
        <span className="cos-num">LaBSE cosine similarity</span>
        <span className="cos-num">{value.toFixed(3)}</span>
      </div>
      <div className="cos-bar">
        <div className="cos-fill" style={{ width: `${pct}%` }} />
      </div>
    </div>
  )
}
