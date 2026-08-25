import { useState } from 'react'
import { pipelineExample as ex, systemPromptRules } from '../data/example.js'
import { corpusStats } from '../data/stats.js'
import { SentimentBadge, CosineGauge } from './bits.jsx'

const STEPS = [
  { id: 0, label: 'Raw Review' },
  { id: 1, label: 'Clean & Filter' },
  { id: 2, label: 'Sentence Split' },
  { id: 3, label: 'Taglish Detection' },
  { id: 4, label: 'Translation' },
  { id: 5, label: 'Human Validation' },
  { id: 6, label: 'Alignment Analysis' },
]

function Removed({ children }) {
  return <span className="hl-remove">{children}</span>
}

function StepBody({ step }) {
  if (step === 0) {
    return (
      <>
        <p className="step-note">
          Product reviews are scraped from a Philippine e-commerce platform. Reviews mix genuine
          feedback with template boilerplate, emojis, URLs — everything a real review box collects.
        </p>
        <div className="demo-box">
          <Removed>Appearance: matte black</Removed>{' '}
          <Removed>Material Quality: okay naman</Removed>
          <br />
          Sobrang ganda ng quality! 😊 Medyo malaki lang sa kanya pero keri pa rin.{' '}
          <Removed>Check out https://shopee.ph/shop123</Removed> sulit!
        </div>
      </>
    )
  }
  if (step === 1) {
    return (
      <>
        <p className="step-note">
          Regex strips structured template fields so formulaic boilerplate can't contaminate the
          data. Encoding errors are fixed, Unicode normalized, emojis / URLs / HTML artifacts
          removed. Reviews outside 3–1,000 characters are dropped, then exact-match deduplication.
        </p>
        <div className="demo-box">
          Sobrang ganda ng quality! Medyo malaki lang sa kanya pero keri pa rin. Check out sulit!
        </div>
        <div className="stat-pills">
          <span className="stat-pill"><b>{corpusStats.reviews.toLocaleString()}</b> valid reviews</span>
        </div>
      </>
    )
  }
  if (step === 2) {
    return (
      <>
        <p className="step-note">
          NLTK's Punkt tokenizer splits each review into sentences. A 5–25 word filter removes
          fragments and run-ons; sentence-level dedup follows.
        </p>
        <div className="arrow-label">Sentence 1</div>
        <div className="demo-box">Sobrang ganda ng quality!</div>
        <div className="arrow-label">Sentence 2 ← our running example</div>
        <div className="demo-box">Medyo malaki lang sa kanya pero keri pa rin.</div>
        <div className="arrow-label">Sentence 3</div>
        <div className="demo-box">Check out sulit!</div>
        <div className="stat-pills">
          <span className="stat-pill"><b>{corpusStats.sentences.toLocaleString()}</b> unique sentences</span>
          <span className="stat-pill">mean length <b>11.53</b> words</span>
        </div>
      </>
    )
  }
  if (step === 3) {
    return (
      <>
        <p className="step-note">
          Off-the-shelf language identifiers misclassify short tokens, so a custom three-tier
          classifier is used: <b>Tier 1</b> curated lexicons (particles, pronouns, domain terms),{' '}
          <b>Tier 2</b> Tagalog affix regexes (nag-, naka-, ...), <b>Tier 3</b> langdetect fallback
          with confidence gating. A sentence needs ≥1 token from each language to count as Taglish.
        </p>
        <div>
          {ex.tokens.map((tok, i) => (
            <span key={i} className={`tok ${tok.lang}`}>
              {tok.t}
              <small>t{tok.tier}</small>
            </span>
          ))}
        </div>
        <div className="ratio-bar">
          <div className="t" style={{ width: `${ex.tlRatio * 100}%` }} />
          <div className="e" style={{ width: `${ex.enRatio * 100}%` }} />
        </div>
        <div className="legend">
          <span className="dot" style={{ background: 'var(--tl)' }} />Tagalog ratio{' '}
          {ex.tlRatio} &nbsp;·&nbsp;
          <span className="dot" style={{ background: 'var(--en)' }} />English ratio {ex.enRatio}
          &nbsp;→ code-switch confirmed ✓
        </div>
        <div className="stat-pills">
          <span className="stat-pill"><b>{corpusStats.taglishSentences.toLocaleString()}</b> Taglish sentences (78.8%)</span>
          <span className="stat-pill">mean TL ratio <b>{corpusStats.tlRatioMean}</b></span>
          <span className="stat-pill">mean EN ratio <b>{corpusStats.enRatioMean}</b></span>
        </div>
      </>
    )
  }
  if (step === 4) {
    return (
      <>
        <p className="step-note">
          2,500 Taglish sentences are sampled and translated zero-shot by Gemma under a strict
          six-rule system prompt designed to preserve tone, sentiment, and natural fluency.
        </p>
        <div className="demo-box">Medyo malaki lang sa kanya pero keri pa rin ,</div>
        <div className="prompt-box">
          <b style={{ color: 'var(--accent)' }}>System Prompt: Taglish-to-English Translation</b>
          <ul>
            {systemPromptRules.map((r, i) => (
              <li key={i}>{r}</li>
            ))}
          </ul>
        </div>
        <div className="arrow-label">Gemma output</div>
        <div className="demo-box">It's a bit too big for them, but it still works.</div>
      </>
    )
  }
  if (step === 5) {
    return (
      <>
        <p className="step-note">
          Three bilingual annotators review every translation via binary accept/reject;
          disagreements go to majority vote, conflicts to manual adjudication. Cohen's κ ={' '}
          {corpusStats.kappa} (moderate) despite {corpusStats.agreementRate}% raw agreement — the
          corpus is so easy that rare edge cases dominate kappa.
        </p>
        <div className="demo-box">
          ✓ accepted ({corpusStats.accepted.toLocaleString()} pairs) · ✎ manually corrected (
          {corpusStats.corrected} pairs)
        </div>
        <div className="stat-pills">
          <span className="stat-pill"><b>−{corpusStats.removedNonTaglish}</b> non-Taglish removed</span>
          <span className="stat-pill"><b>{corpusStats.validatedPairs.toLocaleString()}</b> validated parallel pairs</span>
          <span className="stat-pill">length expansion ×<b>{corpusStats.expansionRatio}</b></span>
        </div>
      </>
    )
  }
  return (
    <>
      <p className="step-note">
        Each pair is scored on two axes: <b>semantic alignment</b> via LaBSE cosine similarity
        (0–1), and <b>sentiment alignment</b> via an XLM-RoBERTa classifier applied to both sides.
        Matching labels ⇒ sentiment preserved.
      </p>
      <div className="demo-box" style={{ display: 'grid', gap: 8 }}>
        <div>TL: Medyo malaki lang sa kanya pero keri pa rin ,</div>
        <div>EN: It's a bit too big for them, but it still works.</div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <span>XLM-R:</span> <SentimentBadge label="positive" /> → <SentimentBadge label="positive" />
          <span className="badge preserved">preserved ✓</span>
        </div>
      </div>
      <CosineGauge value={0.697} />
      <div className="insight">
        <b>But not always:</b> in this same pair Llama flips Positive→Negative. Explore where each
        method breaks down in the comparison below.
      </div>
    </>
  )
}

export default function Stepper() {
  const [step, setStep] = useState(3)
  return (
    <section id="pipeline">
      <h2>The Pipeline</h2>
      <p className="desc">
        One sentence's journey from a messy Shopee review to a validated, scored parallel pair.
        Click any stage.
      </p>
      <div className="card">
        <div className="stepper">
          {STEPS.map((s) => (
            <button
              key={s.id}
              className={`step-dot ${s.id === step ? 'active' : ''} ${s.id < step ? 'done' : ''}`}
              onClick={() => setStep(s.id)}
            >
              {s.label}
            </button>
          ))}
        </div>
        <div className="step-panel">
          <div className="step-kicker">Stage {step + 1} of {STEPS.length}</div>
          <h3>{STEPS[step].label}</h3>
          <StepBody step={step} />
        </div>
      </div>
    </section>
  )
}
