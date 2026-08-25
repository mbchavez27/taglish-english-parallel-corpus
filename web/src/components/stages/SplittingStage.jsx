import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Scissors, ArrowRight, CheckCircle, AlertTriangle } from 'lucide-react'

const container = { hidden: {}, show: { transition: { staggerChildren: 0.2 } } }
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0, transition: { duration: 0.5 } } }

const steps = [
  { label: "HTML Tag Removal", before: "<p class='review'>Ang ganda! ✨</p>", after: "Ang ganda! ✨", icon: "🧹" },
  { label: "Whitespace Normalization", before: "Ang   ganda!    ✨", after: "Ang ganda! ✨", icon: "📐" },
  { label: "Emoji Standardization", before: "Ang ganda! ✨🔥💯", after: "Ang ganda! [positive_emoji]", icon: "😊" },
  { label: "Duplicate Removal", before: "Ang ganda! Ang ganda!", after: "Ang ganda!", icon: "♻️" },
  { label: "Empty Review Filtering", before: "   ", after: "[REMOVED]", icon: "🗑️" },
]

export default function SplittingStage() {
  const [subStep, setSubStep] = useState(0)

  useEffect(() => {
    const timers = steps.map((_, i) =>
      setTimeout(() => setSubStep(i + 1), 800 + i * 600)
    )
    return () => timers.forEach(clearTimeout)
  }, [])

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-8">
        <p className="text-xs font-semibold text-primary uppercase tracking-widest mb-2">Step 2</p>
        <h2 className="text-3xl font-bold mb-2">Text Preprocessing</h2>
        <p className="text-slate-400 max-w-xl">Cleaning and normalizing raw review text for analysis.</p>
      </motion.div>

      <div className="space-y-4 mb-8">
        {steps.map((step, i) => (
          <motion.div
            key={step.label}
            initial={{ opacity: 0, x: -20 }}
            animate={subStep > i ? { opacity: 1, x: 0 } : {}}
            transition={{ duration: 0.5 }}
            className={`bg-surface-elevated rounded-2xl border p-5 ${
              subStep > i ? "border-primary/30" : "border-border opacity-40"
            }`}
          >
            <div className="flex items-center gap-3 mb-3">
              <div className="w-8 h-8 rounded-lg bg-teal-500/20 flex items-center justify-center text-sm">
                {step.icon}
              </div>
              <h3 className="text-sm font-semibold">{step.label}</h3>
              {subStep > i && <CheckCircle className="w-4 h-4 text-green-400 ml-auto" />}
            </div>
            {subStep > i && (
              <div className="flex items-center gap-3 font-mono text-xs">
                <span className="line-through text-slate-500">{step.before}</span>
                <ArrowRight className="w-4 h-4 text-slate-600 shrink-0" />
                <span className={step.after === "[REMOVED]" ? "text-red-400" : "text-green-400"}>
                  {step.after}
                </span>
              </div>
            )}
          </motion.div>
        ))}
      </div>

      <div className="grid md:grid-cols-3 gap-4 mb-6">
        {[
          { label: "Input Reviews", value: "60,883" },
          { label: "After Cleaning", value: "56,026" },
          { label: "Removed", value: "4,857", color: "red" },
        ].map((s) => (
          <div key={s.label} className="bg-surface-elevated rounded-2xl border border-border p-4 text-center">
            <p className="text-[10px] text-slate-500">{s.label}</p>
            <p className={`text-xl font-bold ${s.color === "red" ? "text-red-400" : "text-slate-200"}`}>{s.value}</p>
          </div>
        ))}
      </div>

      {subStep >= 5 && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="bg-primary/10 border border-primary/30 rounded-xl p-4 text-center"
        >
          <CheckCircle className="w-5 h-5 text-primary mx-auto mb-2" />
          <p className="text-sm text-primary-light font-semibold">56,026 clean reviews ready for sentence splitting.</p>
        </motion.div>
      )}
    </motion.div>
  )
}
