import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Database, Scissors, CheckCircle, FileText, Trash2, Filter } from 'lucide-react'

const container = { hidden: {}, show: { transition: { staggerChildren: 0.2 } } }
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0, transition: { duration: 0.5 } } }

export default function PreprocessingStage() {
  const [step, setStep] = useState(0)

  useEffect(() => {
    const timers = [
      setTimeout(() => setStep(1), 600),
      setTimeout(() => setStep(2), 1200),
      setTimeout(() => setStep(3), 1800),
      setTimeout(() => setStep(4), 2400),
      setTimeout(() => setStep(5), 3000),
    ]
    return () => timers.forEach(clearTimeout)
  }, [])

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-8">
        <p className="text-xs font-semibold text-primary uppercase tracking-widest mb-2">Step 1</p>
        <h2 className="text-3xl font-bold mb-2">Data Collection & Preprocessing</h2>
        <p className="text-slate-400 max-w-xl">
          Product reviews scraped from Philippine e-commerce platforms, then cleaned and split into sentences for token-level analysis.
        </p>
      </motion.div>

      <div className="grid md:grid-cols-2 gap-6 mb-6">
        {/* Left: Collection */}
        <motion.div variants={item} className="bg-surface-elevated rounded-2xl border border-border p-6">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 rounded-xl bg-blue-500/20 flex items-center justify-center">
              <Database className="w-5 h-5 text-blue-400" />
            </div>
            <h3 className="text-sm font-semibold">Collection</h3>
          </div>
          <div className="space-y-2.5">
            {[
              { text: "Scrape free-text reviews from Shopee & Lazada", done: step >= 1 },
              { text: "Remove template fields via regex (Appearance:, Material Quality:)", done: step >= 1 },
              { text: "Fix encoding, normalize Unicode, strip emojis/URLs/HTML", done: step >= 2 },
              { text: "Standardize contractions, apply 3–1,000 char filter", done: step >= 2 },
              { text: "Exact-match deduplication at review level", done: step >= 3 },
            ].map((s, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, x: -10 }}
                animate={s.done ? { opacity: 1, x: 0 } : {}}
                transition={{ duration: 0.3 }}
                className="flex items-center gap-2"
              >
                <div className={`w-5 h-5 rounded flex items-center justify-center shrink-0 ${
                  s.done ? "bg-green-500/20" : "bg-surface"
                }`}>
                  {s.done ? <CheckCircle className="w-3 h-3 text-green-400" /> : <div className="w-2 h-2 rounded-full bg-slate-700" />}
                </div>
                <p className={`text-xs ${s.done ? "text-slate-300" : "text-slate-600"}`}>{s.text}</p>
              </motion.div>
            ))}
          </div>
          <div className="mt-4 grid grid-cols-2 gap-3">
            <div className="bg-surface rounded-xl p-3 text-center">
              <p className="text-[10px] text-slate-500">Raw</p>
              <p className="text-lg font-bold text-slate-200">60,883</p>
            </div>
            <div className="bg-primary/10 rounded-xl p-3 text-center border border-primary/30">
              <p className="text-[10px] text-slate-500">Cleaned</p>
              <p className="text-lg font-bold text-primary-light">56,026</p>
            </div>
          </div>
        </motion.div>

        {/* Right: Splitting */}
        <motion.div variants={item} className="bg-surface-elevated rounded-2xl border border-border p-6">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 rounded-xl bg-teal-500/20 flex items-center justify-center">
              <Scissors className="w-5 h-5 text-teal-400" />
            </div>
            <h3 className="text-sm font-semibold">Sentence Splitting</h3>
          </div>
          <div className="space-y-2.5">
            {[
              { text: "NLTK sentence tokenizer splits reviews into sentences", done: step >= 4 },
              { text: "5–25 word count filter (exclude fragments & run-ons)", done: step >= 4 },
              { text: "Sentence-level deduplication", done: step >= 5 },
            ].map((s, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, x: -10 }}
                animate={s.done ? { opacity: 1, x: 0 } : {}}
                transition={{ duration: 0.3 }}
                className="flex items-center gap-2"
              >
                <div className={`w-5 h-5 rounded flex items-center justify-center shrink-0 ${
                  s.done ? "bg-green-500/20" : "bg-surface"
                }`}>
                  {s.done ? <CheckCircle className="w-3 h-3 text-green-400" /> : <div className="w-2 h-2 rounded-full bg-slate-700" />}
                </div>
                <p className={`text-xs ${s.done ? "text-slate-300" : "text-slate-600"}`}>{s.text}</p>
              </motion.div>
            ))}
          </div>
          <div className="mt-4 grid grid-cols-2 gap-3">
            <div className="bg-surface rounded-xl p-3 text-center">
              <p className="text-[10px] text-slate-500">Input</p>
              <p className="text-lg font-bold text-slate-200">56,026</p>
            </div>
            <div className="bg-primary/10 rounded-xl p-3 text-center border border-primary/30">
              <p className="text-[10px] text-slate-500">Sentences</p>
              <p className="text-lg font-bold text-primary-light">62,366</p>
            </div>
          </div>
        </motion.div>
      </div>

      {/* Summary bar */}
      {step >= 5 && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="bg-primary/10 border border-primary/30 rounded-xl p-4 text-center"
        >
          <Filter className="w-5 h-5 text-primary mx-auto mb-2" />
          <p className="text-sm text-primary-light font-semibold">
            62,366 unique sentences ready for Taglish detection.
          </p>
        </motion.div>
      )}
    </motion.div>
  )
}
