import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ArrowRightLeft, CheckCircle, RotateCcw, Zap } from 'lucide-react'
import { examples } from '../../data/examples'

const container = { hidden: {}, show: { transition: { staggerChildren: 0.2 } } }
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0, transition: { duration: 0.5 } } }

const systemPrompt = [
  "You are a Taglish-to-English translator for e-commerce reviews.",
  "Maintain the original sentiment polarity and intensity.",
  "Preserve intensifiers (grabe, sobra, talaga) and hedging markers.",
  "Keep brand names and product names untranslated.",
  "Translate Tagalog filler words (kasi, naman, ba) to natural English equivalents.",
]

export default function TranslationStage() {
  const [isTranslating, setIsTranslating] = useState(false)
  const [currentExample, setCurrentExample] = useState(0)
  const [showResult, setShowResult] = useState(false)

  useEffect(() => {
    const t1 = setTimeout(() => setIsTranslating(true), 1000)
    const t2 = setTimeout(() => { setIsTranslating(false); setShowResult(true) }, 3000)
    return () => { clearTimeout(t1); clearTimeout(t2) }
  }, [currentExample])

  const ex = examples[currentExample]

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-8">
        <p className="text-xs font-semibold text-primary uppercase tracking-widest mb-2">Step 4</p>
        <h2 className="text-3xl font-bold mb-2">Gemma Translation</h2>
        <p className="text-slate-400 max-w-xl">Sentiment-preserving translation with custom system prompt.</p>
      </motion.div>

      <motion.div variants={item} className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6">
        <div className="flex items-center gap-3 mb-4">
          <div className="w-10 h-10 rounded-xl bg-amber-500/20 flex items-center justify-center">
            <Zap className="w-5 h-5 text-amber-400" />
          </div>
          <h3 className="text-sm font-semibold">System Prompt</h3>
        </div>
        <div className="bg-surface rounded-xl p-4 space-y-2">
          {systemPrompt.map((line, i) => (
            <div key={i} className="flex gap-2 text-xs">
              <span className="text-amber-400 shrink-0">•</span>
              <span className="text-slate-400">{line}</span>
            </div>
          ))}
        </div>
      </motion.div>

      <motion.div variants={item} className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-semibold">Translation Demo</h3>
          <div className="flex gap-2">
            {examples.map((_, i) => (
              <button
                key={i}
                onClick={() => { setCurrentExample(i); setShowResult(false); setIsTranslating(false) }}
                className={`w-7 h-7 rounded-lg text-[10px] font-bold transition-all ${
                  i === currentExample ? "bg-primary text-surface" : "bg-surface text-slate-500 hover:text-slate-300"
                }`}
              >
                {i + 1}
              </button>
            ))}
          </div>
        </div>

        <div className="bg-surface rounded-xl p-4 mb-4">
          <p className="text-[10px] text-slate-500 mb-1">Taglish Source</p>
          <p className="font-mono text-sm text-slate-200">{ex.taglish}</p>
          <p className="text-xs text-slate-500 mt-1 italic">{ex.gloss}</p>
        </div>

        <div className="flex items-center justify-center mb-4">
          <ArrowRightLeft className="w-5 h-5 text-slate-600" />
        </div>

        <AnimatePresence mode="wait">
          {isTranslating ? (
            <motion.div
              key="loading"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="bg-surface rounded-xl p-6 flex items-center justify-center"
            >
              <motion.div
                animate={{ rotate: 360 }}
                transition={{ repeat: Infinity, duration: 2, ease: "linear" }}
              >
                <RotateCcw className="w-6 h-6 text-primary" />
              </motion.div>
              <span className="ml-3 text-sm text-slate-400">Translating...</span>
            </motion.div>
          ) : showResult ? (
            <motion.div
              key="result"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="space-y-3"
            >
              {[
                { label: "Gemma (Proposed)", data: ex.gemma, color: "teal", border: "primary" },
                { label: "LLaMA 3.1", data: ex.llama, color: "blue", border: "blue" },
                { label: "Google Translate", data: ex.google, color: "amber", border: "amber" },
              ].map((m) => (
                <div key={m.label} className={`bg-surface rounded-xl p-4 border border-${m.border}/30`}>
                  <div className="flex items-center justify-between">
                    <span className="text-xs text-slate-500">{m.label}</span>
                    <span className={`text-[10px] px-2 py-0.5 rounded font-semibold ${
                      m.data.label === "POSITIVE" ? "bg-green-500/20 text-green-400" :
                      m.data.label === "NEGATIVE" ? "bg-red-500/20 text-red-400" :
                      "bg-yellow-500/20 text-yellow-400"
                    }`}>
                      {m.data.label}
                    </span>
                  </div>
                  <div className="flex items-center gap-3 mt-2">
                    <div className="flex-1 h-2 bg-surface-elevated rounded-full overflow-hidden">
                      <motion.div
                        initial={{ width: 0 }}
                        animate={{ width: `${((m.data.score + 1) / 2) * 100}%` }}
                        transition={{ duration: 0.8, ease: "easeOut" }}
                        className={`h-full rounded-full ${
                          m.data.score > 0 ? "bg-green-500" : m.data.score < 0 ? "bg-red-500" : "bg-yellow-500"
                        }`}
                      />
                    </div>
                    <span className="text-xs font-mono text-slate-400 w-12 text-right">
                      {m.data.score > 0 ? "+" : ""}{m.data.score.toFixed(2)}
                    </span>
                  </div>
                </div>
              ))}
            </motion.div>
          ) : null}
        </AnimatePresence>
      </motion.div>

      <div className="grid md:grid-cols-3 gap-4 mb-6">
        {[
          { label: "Translation Model", value: "Gemma 2 9B" },
          { label: "Method", value: "Zero-shot" },
          { label: "Validated Pairs", value: "2,184" },
        ].map((s) => (
          <div key={s.label} className="bg-surface-elevated rounded-2xl border border-border p-4 text-center">
            <p className="text-[10px] text-slate-500">{s.label}</p>
            <p className="text-sm font-bold text-slate-200">{s.value}</p>
          </div>
        ))}
      </div>

      {showResult && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="bg-primary/10 border border-primary/30 rounded-xl p-4 text-center"
        >
          <CheckCircle className="w-5 h-5 text-primary mx-auto mb-2" />
          <p className="text-sm text-primary-light font-semibold">Gemma best preserves sentiment polarity and intensity.</p>
        </motion.div>
      )}
    </motion.div>
  )
}
