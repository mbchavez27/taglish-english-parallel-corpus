const STAGES = [
  { label: 'Valid reviews (cleaned, deduped)', n: 56026 },
  { label: 'Unique sentences (split + filtered)', n: 62366, grow: true },
  { label: 'Taglish sentences detected', n: 49139, drop: '13,227 non-code-switched' },
  { label: 'Sampled for translation', n: 2500, drop: '46,639 deferred to future work' },
  { label: 'Non-Taglish removed', n: 2184, drop: '314 flagged by annotators' },
  { label: 'Human-validated parallel corpus', n: 2184, drop: '8 corrected · 2,176 accepted as-is' },
]

export default function Funnel() {
  const max = Math.max(...STAGES.map((s) => s.n))
  return (
    <section id="funnel">
      <h2>Data Attrition</h2>
      <p className="desc">
        Every stage of the pipeline filters or grows the corpus. This is where the 49,139-sentence
        pool becomes the 2,184-pair validated corpus.
      </p>
      <div className="card">
        {STAGES.map((s) => (
          <div key={s.label}>
            <div className="funnel-row">
              <span className="label">{s.label}</span>
              <div>
                <div
                  className="funnel-bar"
                  style={{ width: `${(s.n / max) * 100}%`, opacity: s.grow ? 0.65 : 0.95 }}
                />
              </div>
              <span className="n">{s.n.toLocaleString()}</span>
            </div>
            {s.drop && <div className="funnel-drop">↳ {s.drop}</div>}
          </div>
        ))}
        <p style={{ color: 'var(--muted)', fontSize: '0.82rem', marginTop: 16 }}>
          Note: sentence splitting grows the count because reviews contain multiple sentences. The
          remaining 46,955 Taglish sentences stay unverified — future translation & validation work.
        </p>
      </div>
    </section>
  )
}
