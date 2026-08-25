import { useState } from 'react'
import { comparisonExamples } from '../data/examples.js'
import { comparisonExamplesB } from '../data/examples-b.js'
import { SentimentBadge, CosineGauge } from './bits.jsx'

const ALL = [...comparisonExamples, ...comparisonExamplesB]

function MethodCard({ name, who, data }) {
  return (
    <div className="card method-card">
      <h4>{name}</h4>
      <div className="who">{who}</div>
      <div className="trans-quote">“{data.translation}”</div>
      <CosineGauge value={data.cosine} />
      <div className="sent-flow">
        <SentimentBadge label={data.tlSentiment} />
        <span style={{ color: 'var(--muted)' }}>→</span>
        <SentimentBadge label={data.enSentiment} />
        <span className={`badge ${data.preserved ? 'preserved' : 'shifted'}`}>
          {data.preserved ? 'preserved ✓' : 'shifted ✗'}
        </span>
      </div>
    </div>
  )
}

export default function ModelComparison() {
  const [idx, setIdx] = useState(0)
  const ex = ALL[idx]
  return (
    <section id="comparison">
      <h2>Model Showdown</h2>
      <p className="desc">
        The same 2,184 Taglish sources were re-translated by three methods. Pick an example and
        watch where semantic similarity (LaBSE cosine) and sentiment (XLM-RoBERTa) agree — and
        where they betray each other.
      </p>
      <div className="example-picker">
        {ALL.map((e, i) => (
          <button key={e.id} className={i === idx ? 'active' : ''} onClick={() => setIdx(i)}>
            {e.taglish.length > 34 ? e.taglish.slice(0, 34) + '…' : e.taglish}
          </button>
        ))}
      </div>
      <div className="card">
        <div className="arrow-label" style={{ marginTop: 0 }}>Taglish source</div>
        <div className="demo-box">{ex.taglish}</div>
        <div className="gloss">{ex.gloss}</div>
        <div className="method-grid">
          <MethodCard
            name="Gemma 4 31B"
            who="sentiment-preserving prompt · human-validated"
            data={ex.gemma}
          />
          <MethodCard
            name="Llama 3.3 70B"
            who="identical prompt & params (baseline)"
            data={ex.llama}
          />
          <MethodCard
            name="Google Translate"
            who="raw NMT API, no prompting (baseline)"
            data={ex.google}
          />
        </div>
        <div className="insight">
          <b>What's happening:</b> {ex.insight}
        </div>
      </div>
    </section>
  )
}
