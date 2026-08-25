import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Database, CheckCircle, FileText, Trash2 } from 'lucide-react'

const container = { hidden: {}, show: { transition: { staggerChildren: 0.2 } } }
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0, transition: { duration: 0.5 } } }

export default function CollectionStage() {
  const [step, setStep] = useState(0)

  useEffect(() => {
    const timers = [
      setTimeout(() => setStep(1), 600),
      setTimeout(() => setStep(2), 1400),
      setTimeout(() => setStep(3), 2200),
    ]
    return () => timers.forEach(clearTimeout)
  }, [])

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-8">
        <p className="text-xs font-semibold text-primary uppercase tracking-widest mb-2">Step 1</p>
        <h2 className="text-3xl font-bold mb-2">Data Collection & Cleaning</h2>
        <p className="text-slate-400 max-w-xl">
          Product reviews scraped from Philippine e-commerce platforms, then cleaned to isolate free-text portions.
        </p>
      </motion.div>

      {/* Cleaning pipeline */}
      <motion.div variants={item} className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6">
        <h3 className="text-sm font-semibold mb-4">Preprocessing Pipeline</h3>
        <div className="space-y-3">
          {[
            { icon: Trash2, text: "Remove template fields (Appearance:, Material Quality:) via regex", done: step >= 1 },
            { icon: FileText, text: "Fix encoding errors, normalize Unicode, remove emojis/URLs/HTML", done: step >= 1 },
            { icon: FileText, text: "Standardize contractions, apply 3–1,000 char range filter", done: step >= 2 },
            { icon: CheckCircle, text: "Exact-match deduplication at review level", done: step >= 3 },
          ].map((s, i) => {
            const Icon = s.icon
            return (
              <motion.div
                key={i}
                initial={{ opacity: 0, x: -10 }}
                animate={s.done ? { opacity: 1, x: 0 } : {}}
                transition={{ duration: 0.4 }}
                className="flex items-center gap-3"
              >
                <div className={`w-7 h-7 rounded-lg flex items-center justify-center ${
                  s.done ? "bg-green-500/20" : "bg-surface"
                }`}>
                  <Icon className={`w-3.5 h-3.5 ${s.done ? "text-green-400" : "text-slate-600"}`} />
                </div>
                <p className={`text-xs ${s.done ? "text-slate-300" : "text-slate-600"}`}>{s.text}</p>
              </motion.div>
            )
          })}
        </div>
      </motion.div>

      {/* Stats */}
      <div className="grid md:grid-cols-3 gap-4 mb-6">
        {[
          { label: "Raw Reviews", value: "60,883" },
          { label: "After Cleaning", value: "56,026", highlight: true },
          { label: "Char Range", value: "3–1,000" },
        ].map((s) => (
          <div key={s.label} className={`rounded-2xl border p-4 text-center ${
            s.highlight ? "bg-primary/10 border-primary/30" : "bg-surface-elevated border-border"
          }`}>
            <p className="text-[10px] text-slate-500">{s.label}</p>
            <p className={`text-xl font-bold ${s.highlight ? "text-primary-light" : "text-slate-200"}`}>{s.value}</p>
          </div>
        ))}
      </div>
    </motion.div>
  )
}
