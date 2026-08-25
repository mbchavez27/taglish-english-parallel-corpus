import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Languages, CheckCircle, BookOpen, Code, Search, ArrowRight } from 'lucide-react'

const container = { hidden: {}, show: { transition: { staggerChildren: 0.2 } } }
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0, transition: { duration: 0.5 } } }

const tiers = [
  {
    name: "Tier 1: Lexicon Lookup",
    desc: "Curated Tagalog & English lexicons — particles, pronouns, domain terms",
    icon: BookOpen,
    color: "purple",
    detail: "Each token checked against curated word lists. Resolved tokens skip further processing.",
  },
  {
    name: "Tier 2: Affix Pattern Matching",
    desc: "Regex for common Tagalog affixes (mag-, nag-, naka-, -in, -an)",
    icon: Code,
    color: "blue",
    detail: "Identifies inflected Taglish words without an exhaustive dictionary. Handles Filipino's agglutinative morphology.",
  },
  {
    name: "Tier 3: langid.py Fallback",
    desc: "Statistical language ID with low-confidence English filtering",
    icon: Search,
    color: "green",
    detail: "Remaining tokens passed to langid.py. Low-confidence English results removed to prevent misclassification of short/complex tokens.",
  },
]

/* Worked example: "Will order ulit ako kapag may sale."
   Expected flow:
   - Tier 1 lexicon: "Will"→EN, "order"→EN, "kapag"→TL, "may"→TL, "sale"→EN
   - Tier 2 affix: "ulit"→TL (common adverb), "ako"→TL (pronoun)
   - All tokens resolved, 3 EN + 4 TL → Taglish ✓
*/
const workedExample = [
  { token: "Will", tier: 1, lang: "EN", resolvedBy: "lexicon", color: "blue" },
  { token: "order", tier: 1, lang: "EN", resolvedBy: "lexicon", color: "blue" },
  { token: "ulit", tier: 2, lang: "TL", resolvedBy: "affix", color: "purple" },
  { token: "ako", tier: 2, lang: "TL", resolvedBy: "pronoun", color: "purple" },
  { token: "kapag", tier: 1, lang: "TL", resolvedBy: "lexicon", color: "purple" },
  { token: "may", tier: 1, lang: "TL", resolvedBy: "lexicon", color: "purple" },
  { token: "sale", tier: 1, lang: "EN", resolvedBy: "domain", color: "blue" },
  { token: ".", tier: 0, lang: "SYM", resolvedBy: "skip", color: "slate" },
]

export default function DetectionStage() {
  const [activeTier, setActiveTier] = useState(-1)
  const [tokensRevealed, setTokensRevealed] = useState(0)
  const [showResult, setShowResult] = useState(false)

  useEffect(() => {
    const t1 = setTimeout(() => setActiveTier(0), 800)
    const t2 = setTimeout(() => setActiveTier(1), 2200)
    const t3 = setTimeout(() => setActiveTier(2), 3600)
    const tokenTimers = workedExample.map((t, i) =>
      setTimeout(() => setTokensRevealed(i + 1), 1200 + i * 350)
    )
    const tResult = setTimeout(() => setShowResult(true), 5000)
    return () => { clearTimeout(t1); clearTimeout(t2); clearTimeout(t3); clearTimeout(tResult); tokenTimers.forEach(clearTimeout) }
  }, [])

  const enCount = workedExample.filter(t => t.lang === "EN").length
  const tlCount = workedExample.filter(t => t.lang === "TL").length

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-8">
        <p className="text-xs font-semibold text-primary uppercase tracking-widest mb-2">Step 2</p>
        <h2 className="text-3xl font-bold mb-2">Taglish Detection</h2>
        <p className="text-slate-400 max-w-xl">
          A custom 3-tier token-level language identification system. Standard identifiers like langid.py
          are unreliable for short tokens and morphologically complex Taglish words.
        </p>
      </motion.div>

      {/* Worked Example */}
      <motion.div variants={item} className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6">
        <h3 className="text-sm font-semibold mb-1">Worked Example</h3>
        <p className="text-[11px] text-slate-500 mb-4">
          How the system classifies: <span className="font-mono text-slate-300">"Will order ulit ako kapag may sale."</span>
        </p>

        {/* Token display */}
        <div className="bg-surface rounded-xl p-4 mb-4">
          <div className="flex flex-wrap gap-2 font-mono text-sm">
            {workedExample.map((t, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, scale: 0.8 }}
                animate={i < tokensRevealed ? { opacity: 1, scale: 1 } : {}}
                transition={{ duration: 0.3 }}
                className="relative group"
              >
                <span className={`px-2.5 py-1 rounded-lg border ${
                  t.color === "purple" ? "bg-purple-500/20 text-purple-300 border-purple-500/30" :
                  t.color === "blue" ? "bg-blue-500/20 text-blue-300 border-blue-500/30" :
                  "bg-slate-500/20 text-slate-400 border-slate-500/30"
                }`}>
                  {t.token}
                </span>
                {i < tokensRevealed && t.tier > 0 && (
                  <motion.span
                    initial={{ opacity: 0, y: 4 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="absolute -bottom-4 left-1/2 -translate-x-1/2 text-[8px] text-slate-600 whitespace-nowrap"
                  >
                    T{t.tier}
                  </motion.span>
                )}
              </motion.div>
            ))}
          </div>
          <div className="flex gap-4 mt-6 text-[10px]">
            <span className="flex items-center gap-1"><span className="w-2 h-2 rounded bg-purple-500"></span> Tagalog</span>
            <span className="flex items-center gap-1"><span className="w-2 h-2 rounded bg-blue-500"></span> English</span>
            <span className="flex items-center gap-1"><span className="w-2 h-2 rounded bg-slate-500"></span> Symbol</span>
          </div>
        </div>

        {/* Tier resolution timeline */}
        <div className="space-y-3 mb-4">
          {[
            { tier: 1, label: "Tier 1 — Lexicon resolves:", tokens: "Will, order, kapag, may, sale", color: "blue" },
            { tier: 2, label: "Tier 2 — Affix/pronoun resolves:", tokens: "ulit, ako", color: "purple" },
            { tier: 3, label: "Tier 3 — langid.py:", tokens: "(nothing left — all resolved)", color: "green" },
          ].map((r) => (
            <motion.div
              key={r.tier}
              initial={{ opacity: 0, x: -10 }}
              animate={activeTier >= r.tier - 1 ? { opacity: 1, x: 0 } : {}}
              transition={{ duration: 0.4 }}
              className="flex items-center gap-3 text-xs"
            >
              <div className={`w-5 h-5 rounded flex items-center justify-center shrink-0 ${
                activeTier >= r.tier - 1 ? "bg-green-500/20" : "bg-surface"
              }`}>
                {activeTier >= r.tier - 1 ? (
                  <CheckCircle className="w-3 h-3 text-green-400" />
                ) : (
                  <div className="w-2 h-2 rounded-full bg-slate-700" />
                )}
              </div>
              <span className="text-slate-500">{r.label}</span>
              <span className="font-mono text-slate-400">{r.tokens}</span>
            </motion.div>
          ))}
        </div>

        {/* Result */}
        <AnimatePresence>
          {showResult && (
            <motion.div
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              className="bg-primary/10 border border-primary/30 rounded-xl p-4"
            >
              <div className="flex items-center justify-center gap-6 text-sm">
                <div className="text-center">
                  <span className="text-[10px] text-slate-500">EN tokens</span>
                  <p className="font-bold text-blue-400">{enCount}</p>
                </div>
                <div className="text-center">
                  <span className="text-[10px] text-slate-500">TL tokens</span>
                  <p className="font-bold text-purple-400">{tlCount}</p>
                </div>
                <ArrowRight className="w-4 h-4 text-slate-600" />
                <div className="text-center">
                  <span className="text-[10px] text-slate-500">Result</span>
                  <p className="font-bold text-primary-light">Taglish ✓</p>
                </div>
              </div>
              <p className="text-[10px] text-slate-500 text-center mt-2">
                Minimum-presence criterion met: ≥1 Tagalog + ≥1 English token (Bautista, 2004)
              </p>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.div>

      {/* 3-Tier System */}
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
    </motion.div>
  )
}
