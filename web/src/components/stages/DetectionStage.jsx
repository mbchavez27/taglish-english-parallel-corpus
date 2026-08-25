import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Languages, ChevronRight, CheckCircle, AlertCircle } from 'lucide-react'

const container = { hidden: {}, show: { transition: { staggerChildren: 0.2 } } }
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0, transition: { duration: 0.5 } } }

const tiers = [
  {
    name: "Tier 1: Script Detection",
    desc: "Identifies Tagalog words using Baybayin-aware character patterns",
    threshold: "≥ 0.3",
    color: "purple",
    detail: "Pattern matching on Unicode ranges for Tagalog script + common Tagalog affixes (mag-, nag-, -in, -an)",
  },
  {
    name: "Tier 2: Token-Level Tagging",
    desc: "spaCy NER + custom dictionary for individual token classification",
    threshold: "≥ 0.2",
    color: "blue",
    detail: "Each token tagged as EN/TL/MIXED using trained language model + 12,000-word Tagalog dictionary",
  },
  {
    name: "Tier 3: Context-Aware Classification",
    desc: "Rule-based + ML hybrid for sentence-level Taglish classification",
    threshold: "≥ 0.15",
    color: "green",
    detail: "Considers surrounding tokens, POS tags, and sentence structure to resolve ambiguous cases",
  },
]

const tokenExample = [
  { token: "Ang", lang: "TL", color: "purple" },
  { token: "ganda", lang: "TL", color: "purple" },
  { token: "ng", lang: "TL", color: "purple" },
  { token: "product", lang: "EN", color: "blue" },
  { token: "na", lang: "TL", color: "purple" },
  { token: "ito", lang: "TL", color: "purple" },
  { token: "!", lang: "SYM", color: "slate" },
]

export default function DetectionStage() {
  const [activeTier, setActiveTier] = useState(-1)
  const [tokensRevealed, setTokensRevealed] = useState(0)

  useEffect(() => {
    const t1 = setTimeout(() => setActiveTier(0), 1000)
    const t2 = setTimeout(() => setActiveTier(1), 2500)
    const t3 = setTimeout(() => setActiveTier(2), 4000)
    const tokenTimers = tokenExample.map((_, i) =>
      setTimeout(() => setTokensRevealed(i + 1), 1500 + i * 300)
    )
    return () => { clearTimeout(t1); clearTimeout(t2); clearTimeout(t3); tokenTimers.forEach(clearTimeout) }
  }, [])

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-8">
        <p className="text-xs font-semibold text-primary uppercase tracking-widest mb-2">Step 3</p>
        <h2 className="text-3xl font-bold mb-2">Taglish Detection</h2>
        <p className="text-slate-400 max-w-xl">3-tier token-level classification for code-switched sentences.</p>
      </motion.div>

      <motion.div variants={item} className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6">
        <h3 className="text-sm font-semibold mb-4">Token-Level Analysis Example</h3>
        <div className="bg-surface rounded-xl p-4 flex flex-wrap gap-2 font-mono text-sm">
          {tokenExample.map((t, i) => (
            <motion.span
              key={i}
              initial={{ opacity: 0, scale: 0.8 }}
              animate={i < tokensRevealed ? { opacity: 1, scale: 1 } : {}}
              transition={{ duration: 0.3 }}
              className={`px-2 py-1 rounded-lg ${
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

      <div className="space-y-4 mb-8">
        {tiers.map((tier, i) => (
          <motion.div
            key={tier.name}
            variants={item}
            className={`bg-surface-elevated rounded-2xl border p-5 transition-all ${
              activeTier >= i ? "border-primary/30" : "border-border opacity-40"
            }`}
          >
            <div className="flex items-center gap-3 mb-2">
              <div className={`w-8 h-8 rounded-lg bg-${tier.color}-500/20 flex items-center justify-center`}>
                <Languages className={`w-4 h-4 text-${tier.color}-400`} />
              </div>
              <div className="flex-1">
                <h3 className="text-sm font-semibold">{tier.name}</h3>
                <p className="text-xs text-slate-500">{tier.desc}</p>
              </div>
              <span className="text-[10px] px-2 py-0.5 rounded bg-surface text-slate-400 font-mono">
                {tier.threshold}
              </span>
              {activeTier >= i && <CheckCircle className="w-4 h-4 text-green-400" />}
            </div>
            {activeTier >= i && (
              <motion.p
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="text-xs text-slate-400 ml-11"
              >
                {tier.detail}
              </motion.p>
            )}
          </motion.div>
        ))}
      </div>

      <div className="grid md:grid-cols-3 gap-4 mb-6">
        {[
          { label: "Total Sentences", value: "62,366" },
          { label: "Taglish Detected", value: "49,139", highlight: true },
          { label: "Detection Rate", value: "78.8%", highlight: true },
        ].map((s) => (
          <div key={s.label} className={`rounded-2xl border p-4 text-center ${
            s.highlight ? "bg-primary/10 border-primary/30" : "bg-surface-elevated border-border"
          }`}>
            <p className="text-[10px] text-slate-500">{s.label}</p>
            <p className={`text-xl font-bold ${s.highlight ? "text-primary-light" : "text-slate-200"}`}>{s.value}</p>
          </div>
        ))}
      </div>

      {activeTier >= 2 && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="bg-primary/10 border border-primary/30 rounded-xl p-4 text-center"
        >
          <CheckCircle className="w-5 h-5 text-primary mx-auto mb-2" />
          <p className="text-sm text-primary-light font-semibold">49,139 Taglish sentences identified for translation.</p>
        </motion.div>
      )}
    </motion.div>
  )
}
