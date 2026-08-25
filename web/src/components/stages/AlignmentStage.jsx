import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { BarChart3, CheckCircle, TrendingUp } from 'lucide-react'

const container = { hidden: {}, show: { transition: { staggerChildren: 0.2 } } }
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0, transition: { duration: 0.5 } } }

const metrics = [
  { method: "Gemma (Proposed)", labse: 0.87, xlmr: 82.4, color: "teal", best: true },
  { method: "LLaMA 3.1", labse: 0.79, xlmr: 74.1, color: "blue", best: false },
  { method: "Google Translate", labse: 0.71, xlmr: 68.9, color: "amber", best: false },
]

const failureModes = [
  { mode: "Negation Flip", count: 142, pct: "5.7%", severity: "high" },
  { mode: "Slang Loss", count: 89, pct: "3.6%", severity: "medium" },
  { mode: "Brand Mistranslation", count: 34, pct: "1.4%", severity: "low" },
  { mode: "Filler Overtranslation", count: 67, pct: "2.7%", severity: "medium" },
]

export default function AlignmentStage() {
  const [showMetrics, setShowMetrics] = useState(false)
  const [showFailures, setShowFailures] = useState(false)

  useEffect(() => {
    const t1 = setTimeout(() => setShowMetrics(true), 1200)
    const t2 = setTimeout(() => setShowFailures(true), 2800)
    return () => { clearTimeout(t1); clearTimeout(t2) }
  }, [])

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-8">
        <p className="text-xs font-semibold text-primary uppercase tracking-widest mb-2">Step 5</p>
        <h2 className="text-3xl font-bold mb-2">Alignment Scoring</h2>
        <p className="text-slate-400 max-w-xl">Measuring semantic and sentiment consistency across translations.</p>
      </motion.div>

      {showMetrics && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 rounded-xl bg-green-500/20 flex items-center justify-center">
              <BarChart3 className="w-5 h-5 text-green-400" />
            </div>
            <h3 className="text-sm font-semibold">Model Comparison</h3>
          </div>

          <div className="space-y-4">
            {metrics.map((m) => (
              <div key={m.method} className={`bg-surface rounded-xl p-4 border ${m.best ? "border-primary/30" : "border-border"}`}>
                <div className="flex items-center justify-between mb-3">
                  <span className="text-sm font-semibold">{m.method}</span>
                  {m.best && <span className="text-[10px] px-2 py-0.5 rounded bg-primary/20 text-primary-light font-semibold">Best</span>}
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <p className="text-[10px] text-slate-500 mb-1">LaBSE Cosine Similarity</p>
                    <div className="flex items-center gap-2">
                      <div className="flex-1 h-2 bg-surface-elevated rounded-full overflow-hidden">
                        <motion.div
                          initial={{ width: 0 }}
                          animate={{ width: `${m.labse * 100}%` }}
                          transition={{ duration: 0.8, ease: "easeOut" }}
                          className="h-full bg-green-500 rounded-full"
                        />
                      </div>
                      <span className="text-xs font-mono text-slate-300">{m.labse.toFixed(2)}</span>
                    </div>
                  </div>
                  <div>
                    <p className="text-[10px] text-slate-500 mb-1">XLM-R Sentiment Accuracy</p>
                    <div className="flex items-center gap-2">
                      <div className="flex-1 h-2 bg-surface-elevated rounded-full overflow-hidden">
                        <motion.div
                          initial={{ width: 0 }}
                          animate={{ width: `${m.xlmr}%` }}
                          transition={{ duration: 0.8, ease: "easeOut", delay: 0.2 }}
                          className="h-full bg-blue-500 rounded-full"
                        />
                      </div>
                      <span className="text-xs font-mono text-slate-300">{m.xlmr}%</span>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      )}

      {showFailures && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 rounded-xl bg-red-500/20 flex items-center justify-center">
              <TrendingUp className="w-5 h-5 text-red-400" />
            </div>
            <h3 className="text-sm font-semibold">Failure Mode Analysis</h3>
          </div>

          <div className="space-y-3">
            {failureModes.map((f) => (
              <div key={f.mode} className="bg-surface rounded-xl p-4 flex items-center gap-4">
                <div className={`w-2 h-8 rounded-full ${
                  f.severity === "high" ? "bg-red-500" : f.severity === "medium" ? "bg-yellow-500" : "bg-slate-500"
                }`} />
                <div className="flex-1">
                  <p className="text-sm font-semibold">{f.mode}</p>
                  <p className="text-[10px] text-slate-500">{f.count} instances ({f.pct})</p>
                </div>
                <span className={`text-[10px] px-2 py-0.5 rounded font-semibold ${
                  f.severity === "high" ? "bg-red-500/20 text-red-400" :
                  f.severity === "medium" ? "bg-yellow-500/20 text-yellow-400" :
                  "bg-slate-500/20 text-slate-400"
                }`}>
                  {f.severity}
                </span>
              </div>
            ))}
          </div>
        </motion.div>
      )}

      {showFailures && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="bg-primary/10 border border-primary/30 rounded-xl p-4 text-center"
        >
          <CheckCircle className="w-5 h-5 text-primary mx-auto mb-2" />
          <p className="text-sm text-primary-light font-semibold">Gemma shows strongest alignment with lowest failure rate.</p>
        </motion.div>
      )}
    </motion.div>
  )
}
