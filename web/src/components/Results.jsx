import { methodSummary } from '../data/stats.js'
import { failureModes } from '../data/example.js'

const CLASS_COLORS = {
  positive: 'var(--pos)',
  neutral: 'var(--neu)',
  negative: 'var(--neg)',
}

function GroupedBars() {
  return (
    <div className="card grouped-bars">
      <h3 style={{ marginTop: 0, fontSize: '1rem' }}>Sentiment preservation by class</h3>
      {['positive', 'neutral', 'negative'].map((cls) => (
        <div key={cls} className="gb-group">
          <div className="gb-title">Source sentiment: {cls}</div>
          {methodSummary.map((m) => (
            <div key={m.short} className="gb-row">
              <span>{m.short}</span>
              <div className="gb-track">
                <div
                  className="gb-fill"
                  style={{ width: `${m.perClass[cls]}%`, background: CLASS_COLORS[cls] }}
                />
              </div>
              <span className="gb-val">{m.perClass[cls]}%</span>
            </div>
          ))}
        </div>
      ))}
      <p style={{ color: 'var(--muted)', fontSize: '0.8rem' }}>
        Overall rates look identical (88–89%) because reviews skew Positive. Per-class rates reveal
        the real story: Neutral and Negative are where meaning dies in translation.
      </p>
    </div>
  )
}

function Headline() {
  const g = methodSummary[0]
  return (
    <div className="card">
      <h3 style={{ marginTop: 0, fontSize: '1rem' }}>Headline numbers</h3>
      <div className="big-stat">{g.overallRate}%<span> overall preserved (Gemma)</span></div>
      <div className="kv">LaBSE cosine mean: Gemma {g.cosineMean} · Llama {methodSummary[1].cosineMean} · Google {methodSummary[2].cosineMean}</div>
      <div className="kv" style={{ marginTop: 10 }}>
        Semantic vs. affective:{' '}
        <b style={{ color: 'var(--good)' }}>preserved pairs cos = 0.763</b>{' '}
        vs <b style={{ color: 'var(--bad)' }}>shifted = 0.732</b>{' '}
        — Mann-Whitney U = 273,896, p &lt; 0.0001.
      </div>
      <p style={{ color: 'var(--muted)', fontSize: '0.85rem', marginTop: 12 }}>
        Higher semantic alignment is a <i>necessary but not sufficient</i> condition for sentiment
        preservation: pairs above cosine 0.80 still shift polarity when intensifiers get flattened.
      </p>
      <div style={{ marginTop: 10 }}>
        <b style={{ fontSize: '0.85rem' }}>Top shifts (Gemma):</b>
        <ul style={{ margin: '6px 0 0', paddingLeft: 18, fontSize: '0.85rem', color: 'var(--muted)' }}>
          {g.topShifts.map((s) => (
            <li key={s}>{s}</li>
          ))}
        </ul>
      </div>
    </div>
  )
}

export default function Results() {
  return (
    <>
      <section id="results">
        <h2>Results</h2>
        <p className="desc">
          Aggregated over all 2,184 validated pairs per method. The paradox of this corpus: the
          method with the <i>worst</i> fluency (Google Translate) scores the <i>highest</i>{' '}
          semantic similarity — surface overlap isn't translation quality.
        </p>
        <div className="results-grid">
          <Headline />
          <GroupedBars />
        </div>
      </section>
      <section id="failures">
        <h2>Why Sentiment Shifts</h2>
        <p className="desc">
          Four failure modes explain most divergences between high semantic scores and flipped
          sentiment labels.
        </p>
        <div className="failure-grid">
          {failureModes.map((f) => (
            <div key={f.title} className="card fail-card">
              <h4>{f.title}</h4>
              <div className="tl-term">{f.taglish}</div>
              <p>{f.body}</p>
            </div>
          ))}
        </div>
      </section>
    </>
  )
}
