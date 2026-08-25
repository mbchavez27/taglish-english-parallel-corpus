import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ArrowRightLeft, CheckCircle, RotateCcw, Zap, Users, AlertTriangle } from 'lucide-react'
import { examples } from '../../data/examples'

const container = { hidden: {}, show: { transition: { staggerChildren: 0.2 } } }
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0, transition: { duration: 0.5 } } }

const systemPromptRules = [
  { rule: "Preserve the original tone, sentiment, and intent exactly." },
  { rule: 'Use singular "they/them" for gender-neutral Filipino pronouns (siya/niya).' },
  { rule: "Translate naturally, not word-for-word — produce English a native speaker would say." },
  { rule: "Ensure the entire meaning is captured; do not omit details like measurements or secondary clauses." },
  { rule: "Do not explain, annotate, or add any text beyond the translation itself." },
  { rule: "If the input is already fully in English, return it unchanged." },
]

export default function TranslationStage() {
  const [currentExample, setCurrentExample] = useState(0)
  const [subStep, setSubStep] = useState(0)
  const [showValidation, setShowValidation] = useState(false)

  useEffect(() => {
    setSubStep(0)
    const t1 = setTimeout(() => setSubStep(1), 800)
    const t2 = setTimeout(() => setSubStep(2), 2000)
    const t3 = setTimeout(() => setSubStep(3), 3500)
    const t4 = setTimeout(() => setShowValidation(true), 5000)
    return () => { clearTimeout(t1); clearTimeout(t2); clearTimeout(t3); clearTimeout(t4) }
  }, [currentExample])

  const ex = examples[currentExample]

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-8">
        <p className="text-xs font-semibold text-primary uppercase tracking-widest mb-2">Step 4</p>
        <h2 className="text-3xl font-bold mb-2">Machine-Proposed, Human-Validated Translation</h2>
        <p className="text-slate-400 max-w-xl">
          Zero-shot translation with a sentiment-preserving system prompt, validated by 3 bilingual annotators.
        </p>
      </motion.div>

      {/* System Prompt — Table 1 from paper */}
      <motion.div variants={item} className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6">
        <div className="flex items-center gap-3 mb-4">
          <div className="w-10 h-10 rounded-xl bg-amber-500/20 flex items-center justify-center">
            <Zap className="w-5 h-5 text-amber-400" />
          </div>
          <div>
            <h3 className="text-sm font-semibold">System Prompt (Table 1)</h3>
            <p className="text-[10px] text-slate-500">Zero-shot prompt provided to Gemma 4 31B</p>
          </div>
        </div>
        <div className="bg-surface rounded-xl p-4 space-y-2.5">
          {systemPromptRules.map((r, i) => (
            <div key={i} className="flex gap-2 text-xs">
              <span className="text-amber-400 shrink-0 font-mono">{i + 1}.</span>
              <span className="text-slate-400 leading-relaxed">{r.rule}</span>
            </div>
          ))}
        </div>
      </motion.div>

      {/* Translation Demo */}
      <motion.div variants={item} className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-semibold">Translation Comparison</h3>
          <div className="flex gap-1.5">
            {examples.map((_, i) => (
              <button
                key={i}
                onClick={() => { setCurrentExample(i); setSubStep(0); setShowValidation(false) }}
                className={`w-7 h-7 rounded-lg text-[10px] font-bold transition-all ${
                  i === currentExample ? "bg-primary text-surface" : "bg-surface text-slate-500 hover:text-slate-300"
                }`}
              >
                {i + 1}
              </button>
            ))}
          </div>
        </div>

        {/* Source */}
        <div className="bg-surface rounded-xl p-4 mb-3">
          <p className="text-[10px] text-slate-500 mb-1">Taglish Source (ID #{ex.id})</p>
          <p className="font-mono text-sm text-slate-200">{ex.taglish}</p>
          <p className="text-xs text-slate-500 mt-1 italic">"{ex.gloss}"</p>
        </div>

        <div className="flex items-center justify-center mb-3">
          <ArrowRightLeft className="w-4 h-4 text-slate-600" />
        </div>

        {/* Model translations with animated sentiment bars */}
        <AnimatePresence mode="wait">
          {subStep >= 1 && (
            <motion.div
              key="gemma"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              className={`bg-surface rounded-xl p-4 mb-2 border ${ex.gemma.label === ex.llama.label && ex.gemma.label === ex.google.label ? "border-border" : "border-primary/30"}`}
            >
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-slate-500">Gemma 4 31B (Proposed)</span>
                <span className={`text-[10px] px-2 py-0.5 rounded font-semibold ${
                  ex.gemma.label === "POSITIVE" ? "bg-green-500/20 text-green-400" :
                  ex.gemma.label === "NEGATIVE" ? "bg-red-500/20 text-red-400" :
                  "bg-yellow-500/20 text-yellow-400"
                }`}>{ex.gemma.label}</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="flex-1 h-2 bg-surface-elevated rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${((ex.gemma.score + 1) / 2) * 100}%` }}
                    transition={{ duration: 0.8, ease: "easeOut" }}
                    className={`h-full rounded-full ${ex.gemma.score > 0 ? "bg-green-500" : ex.gemma.score < 0 ? "bg-red-500" : "bg-yellow-500"}`}
                  />
                </div>
                <span className="text-xs font-mono text-slate-400 w-12 text-right">
                  {ex.gemma.score > 0 ? "+" : ""}{ex.gemma.score.toFixed(2)}
                </span>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        <AnimatePresence mode="wait">
          {subStep >= 2 && (
            <motion.div
              key="llama"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              className="bg-surface rounded-xl p-4 mb-2 border border-border"
            >
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-slate-500">LLaMA 3.3 70B (Baseline)</span>
                <span className={`text-[10px] px-2 py-0.5 rounded font-semibold ${
                  ex.llama.label === "POSITIVE" ? "bg-green-500/20 text-green-400" :
                  ex.llama.label === "NEGATIVE" ? "bg-red-500/20 text-red-400" :
                  "bg-yellow-500/20 text-yellow-400"
                }`}>{ex.llama.label}</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="flex-1 h-2 bg-surface-elevated rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${((ex.llama.score + 1) / 2) * 100}%` }}
                    transition={{ duration: 0.8, ease: "easeOut" }}
                    className={`h-full rounded-full ${ex.llama.score > 0 ? "bg-green-500" : ex.llama.score < 0 ? "bg-red-500" : "bg-yellow-500"}`}
                  />
                </div>
                <span className="text-xs font-mono text-slate-400 w-12 text-right">
                  {ex.llama.score > 0 ? "+" : ""}{ex.llama.score.toFixed(2)}
                </span>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        <AnimatePresence mode="wait">
          {subStep >= 2 && (
            <motion.div
              key="google"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              className="bg-surface rounded-xl p-4 mb-3 border border-border"
            >
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-slate-500">Google Translate (Baseline)</span>
                <span className={`text-[10px] px-2 py-0.5 rounded font-semibold ${
                  ex.google.label === "POSITIVE" ? "bg-green-500/20 text-green-400" :
                  ex.google.label === "NEGATIVE" ? "bg-red-500/20 text-red-400" :
                  "bg-yellow-500/20 text-yellow-400"
                }`}>{ex.google.label}</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="flex-1 h-2 bg-surface-elevated rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${((ex.google.score + 1) / 2) * 100}%` }}
                    transition={{ duration: 0.8, ease: "easeOut" }}
                    className={`h-full rounded-full ${ex.google.score > 0 ? "bg-green-500" : ex.google.score < 0 ? "bg-red-500" : "bg-yellow-500"}`}
                  />
                </div>
                <span className="text-xs font-mono text-slate-400 w-12 text-right">
                  {ex.google.score > 0 ? "+" : ""}{ex.google.score.toFixed(2)}
                </span>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Annotation from paper */}
        {subStep >= 3 && ex.note && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="bg-surface rounded-xl p-3 border border-amber-500/20"
          >
            <div className="flex items-start gap-2">
              <AlertTriangle className="w-3.5 h-3.5 text-amber-400 mt-0.5 shrink-0" />
              <p className="text-[11px] text-amber-300/80 leading-relaxed">{ex.note}</p>
            </div>
          </motion.div>
        )}
      </motion.div>

      {/* Validation Pipeline Stats */}
      {showValidation && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 rounded-xl bg-green-500/20 flex items-center justify-center">
              <Users className="w-5 h-5 text-green-400" />
            </div>
            <div>
              <h3 className="text-sm font-semibold">Human Validation Pipeline</h3>
              <p className="text-[10px] text-slate-500">3 bilingual annotators, binary acceptance task</p>
            </div>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
            {[
              { label: "Selected for Translation", value: "2,500" },
              { label: "Removed (Non-Taglish)", value: "314" },
              { label: "Validated Pairs", value: "2,184", highlight: true },
              { label: "Accepted (No Edits)", value: "2,176 (99.6%)" },
            ].map((s) => (
              <div key={s.label} className={`rounded-xl border p-3 text-center ${
                s.highlight ? "bg-primary/10 border-primary/30" : "bg-surface border-border"
              }`}>
                <p className="text-[10px] text-slate-500">{s.label}</p>
                <p className={`text-sm font-bold ${s.highlight ? "text-primary-light" : "text-slate-200"}`}>{s.value}</p>
              </div>
            ))}
          </div>

          <div className="bg-surface rounded-xl p-3 flex items-center gap-3">
            <div className="text-center flex-1">
              <p className="text-[10px] text-slate-500">Mean Pairwise Agreement</p>
              <p className="text-sm font-bold text-green-400">99.73%</p>
            </div>
            <div className="w-px h-8 bg-border"></div>
            <div className="text-center flex-1">
              <p className="text-[10px] text-slate-500">Cohen's Kappa (mean)</p>
              <p className="text-sm font-bold text-yellow-400">κ = 0.5733</p>
            </div>
            <div className="w-px h-8 bg-border"></div>
            <div className="text-center flex-1">
              <p className="text-[10px] text-slate-500">Length Expansion Ratio</p>
              <p className="text-sm font-bold text-slate-300">1.14×</p>
            </div>
          </div>
          <p className="text-[10px] text-slate-500 mt-2 text-center">
            High raw agreement but moderate κ — the few challenging edge cases are disproportionately impactful due to class imbalance.
            8 pairs (0.4%) required manual correction. Disagreements resolved by majority vote.
          </p>
        </motion.div>
      )}

      {/* Model names */}
      {showValidation && (
        <div className="grid md:grid-cols-3 gap-4 mb-6">
          {[
            { model: "Gemma 4 31B", role: "Proposed", note: "Zero-shot, temp=0.0, max=256 tokens" },
            { model: "LLaMA 3.3 70B", role: "Baseline (LLM)", note: "Same prompt & params as Gemma" },
            { model: "Google Translate", role: "Baseline (NMT)", note: "Public API, no custom prompting" },
          ].map((m) => (
            <div key={m.model} className={`bg-surface-elevated rounded-2xl border p-4 ${
              m.role === "Proposed" ? "border-primary/30" : "border-border"
            }`}>
              <p className="text-sm font-semibold">{m.model}</p>
              <p className="text-[10px] text-slate-500">{m.role}</p>
              <p className="text-[10px] text-slate-500 mt-1">{m.note}</p>
            </div>
          ))}
        </div>
      )}
    </motion.div>
  )
}
