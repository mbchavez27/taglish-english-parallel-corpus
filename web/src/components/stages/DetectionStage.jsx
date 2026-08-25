import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Languages, CheckCircle, BookOpen, Code, Search } from 'lucide-react'

const container = { hidden: {}, show: { transition: { staggerChildren: 0.2 } } }
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0, transition: { duration: 0.5 } } }

const tiers = [
  {
    name: "Tier 1: Lexicon Lookup",
    desc: "Curated Tagalog & English lexicons covering common particles, pronouns, and domain-specific terms",
    icon: BookOpen,
    color: "purple",
    detail: "Each token checked against curated word lists — Tagalog particles (ang, ng, sa, mga), pronouns (ako, ikaw, siya), and e-commerce domain terms (Shopee, seller, cod). Tokens resolved here skip further processing.",
  },
  {
    name: "Tier 2: Affix Pattern Matching",
    desc: "Regular expressions for common Tagalog affixes (mag-, nag-, naka-, -in, -an)",
    icon: Code,
    color: "blue",
    detail: "Unresolved tokens are checked against morphological patterns. Identifies inflected Tagalog word forms (e.g., nag-order, naka-receive) without requiring an exhaustive word list. Handles the agglutinative nature of Filipino.",
  },
  {
    name: "Tier 3: langid.py Fallback",
    desc: "Statistical language identification with low-confidence English filtering",
    icon: Search,
    color: "green",
    detail: "Remaining tokens passed to langid.py as a fallback. Low-confidence English classifications are removed to prevent misclassification of short tokens and morphologically complex Taglish words — the key weakness of standard identifiers.",
  },
]

const tokenExample = [
  { token: "Will", lang: "EN", color: "blue" },
  { token: "order", lang: "EN", color: "blue" },
  { token: "ulit", lang: "TL", color: "purple" },
  { token: "ako", lang: "TL", color: "purple" },
  { token: "kapag", lang: "TL", color: "purple" },
  { token: "may", lang: "TL", color: "purple" },
  { token: "sale", lang: "EN", color: "blue" },
  { token: ".", lang: "SYM", color: "slate" },
]

export default function DetectionStage() {
  const [activeTier, setActiveTier] = useState(-1)
  const [tokensRevealed, setTokensRevealed] = useState(0)

  useEffect(() => {
    const t1 = setTimeout(() => setActiveTier(0), 800)
    const t2 = setTimeout(() => setActiveTier(1), 2200)
    const t3 = setTimeout(() => setActiveTier(2), 3600)
    const tokenTimers = tokenExample.map((_, i) =>
      setTimeout(() => setTokensRevealed(i + 1), 1200 + i * 250)
    )
    return () => { clearTimeout(t1); clearTimeout(t2); clearTimeout(t3); tokenTimers.forEach(clearTimeout) }
  }, [])

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-8">
        <p className="text-xs font-semibold text-primary uppercase tracking-widest mb-2">Step 3</p>
        <h2 className="text-3xl font-bold mb-2">Taglish Detection</h2>
        <p className="text-slate-400 max-w-xl">
          A custom 3-tier token-level language identification system — because standard identifiers like langid.py
          are unreliable for short tokens and morphologically complex Taglish words.
        </p>
      </motion.div>

      {/* Token-level analysis example */}
      <motion.div variants={item} className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6">
        <h3 className="text-sm font-semibold mb-2">Token-Level Analysis</h3>
        <p className="text-xs text-slate-500 mb-4">
          Each token classified independently — a sentence is Taglish if it contains ≥1 token from each language (Bautista, 2004).
        </p>
        <div className="bg-surface rounded-xl p-4 flex flex-wrap gap-2 font-mono text-sm">
          {tokenExample.map((t, i) => (
            <motion.span
              key={i}
              initial={{ opacity: 0, scale: 0.8 }}
              animate={i < tokensRevealed ? { opacity: 1, scale: 1 } : {}}
              transition={{ duration: 0.3 }}
              className={`px-2.5 py-1 rounded-lg ${
                t.color === "purple" ? "bg-purple-500/20 text-purple-300 border border-purple-500/30" :
                t.color === "blue" ? "bg-blue-500/20 text-blue-300 border border-blue-500/30" :
                "bg-slate-500/20 text-slate-400 border border-slate-500/30"
              }`}
            >
              {t.token}
              <span className="text-[8px] ml-1 opacity-60">{t.lang}</span>
            </motion.span>
          ))}
        </div>
        <div className="flex gap-4 mt-3 text-[10px]">
          <span className="flex items-center gap-1"><span className="w-2 h-2 rounded bg-purple-500"></span> Tagalog</span>
          <span className="flex items-center gap-1"><span className="w-2 h-2 rounded bg-blue-500"></span> English</span>
          <span className="flex items-center gap-1"><span className="w-2 h-2 rounded bg-slate-500"></span> Symbol</span>
        </div>
      </motion.div>

      {/* 3-Tier Detection System */}
      <div className="space-y-4 mb-8">
        {tiers.map((tier, i) => {
          const Icon = tier.icon
          return (
            <motion.div
              key={tier.name}
              variants={item}
              className={`bg-surface-elevated rounded-2xl border p-5 transition-all ${
                activeTier >= i ? "border-primary/30" : "border-border opacity-40"
              }`}
            >
              <div className="flex items-center gap-3 mb-2">
                <div className={`w-8 h-8 rounded-lg bg-${tier.color}-500/20 flex items-center justify-center`}>
                  <Icon className={`w-4 h-4 text-${tier.color}-400`} />
                </div>
                <div className="flex-1">
                  <h3 className="text-sm font-semibold">{tier.name}</h3>
                  <p className="text-xs text-slate-500">{tier.desc}</p>
                </div>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-surface text-slate-400">
                  Tier {i + 1}
                </span>
                {activeTier >= i && <CheckCircle className="w-4 h-4 text-green-400" />}
              </div>
              {activeTier >= i && (
                <motion.p
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="text-xs text-slate-400 ml-11 leading-relaxed"
                >
                  {tier.detail}
                </motion.p>
              )}
            </motion.div>
          )
        })}
      </div>

      {/* Corpus Stats */}
      <div className="grid md:grid-cols-4 gap-4 mb-6">
        {[
          { label: "Unique Sentences", value: "62,366" },
          { label: "Taglish Detected", value: "49,139", highlight: true },
          { label: "Detection Rate", value: "78.8%", highlight: true },
          { label: "Mean TL Token Ratio", value: "0.53 (SD 0.22)" },
        ].map((s) => (
          <div key={s.label} className={`rounded-2xl border p-4 text-center ${
            s.highlight ? "bg-primary/10 border-primary/30" : "bg-surface-elevated border-border"
          }`}>
            <p className="text-[10px] text-slate-500">{s.label}</p>
            <p className={`text-lg font-bold ${s.highlight ? "text-primary-light" : "text-slate-200"}`}>{s.value}</p>
          </div>
        ))}
      </div>

      {/* Why standard identifiers fail */}
      {activeTier >= 2 && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="bg-amber-500/10 border border-amber-500/30 rounded-xl p-4"
        >
          <p className="text-xs text-amber-300/80 leading-relaxed">
            <span className="font-semibold text-amber-300">Why not just use langid.py?</span>{" "}
            Standard language identifiers misclassify short tokens and morphologically complex Taglish words.
            For example, "pina-ship" (had it shipped) treats the root as a named entity — "pina" gets translated as "pineapple".
            The 3-tier system resolves this by checking lexicons and affix patterns first, using langid.py only as a last resort.
          </p>
        </motion.div>
      )}
    </motion.div>
  )
}
