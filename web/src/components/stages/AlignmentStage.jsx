import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { BarChart3, AlertTriangle, CheckCircle, TrendingUp, ArrowRight } from 'lucide-react'
import { sentimentPreservation, failureModes, semanticAlignment } from '../../data/pipeline-steps'

const container = { hidden: {}, show: { transition: { staggerChildren: 0.2 } } }
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0, transition: { duration: 0.5 } } }

export default function AlignmentStage() {
  const [subStep, setSubStep] = useState(0)

  useEffect(() => {
    const t1 = setTimeout(() => setSubStep(1), 1000)
    const t2 = setTimeout(() => setSubStep(2), 2500)
    const t3 = setTimeout(() => setSubStep(3), 4000)
    const t4 = setTimeout(() => setSubStep(4), 5500)
    return () => { clearTimeout(t1); clearTimeout(t2); clearTimeout(t3); clearTimeout(t4) }
  }, [])

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-8">
        <p className="text-xs font-semibold text-primary uppercase tracking-widest mb-2">Step 5</p>
        <h2 className="text-3xl font-bold mb-2">Alignment Analysis</h2>
        <p className="text-slate-400 max-w-xl">
          Measuring whether sentiment polarity is preserved when translating Taglish to English — using
          LaBSE for semantic similarity and XLM-RoBERTa for sentiment classification.
        </p>
      </motion.div>

      {/* Sentiment Preservation Table — Table 2 from paper */}
      {subStep >= 1 && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 rounded-xl bg-green-500/20 flex items-center justify-center">
              <BarChart3 className="w-5 h-5 text-green-400" />
            </div>
            <div>
              <h3 className="text-sm font-semibold">Sentiment Preservation Rates (Table 2)</h3>
              <p className="text-[10px] text-slate-500">XLM-RoBERTa classification on 2,184 validated pairs</p>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-border">
                  <th className="text-left py-2 px-3 text-slate-500 font-medium">Method</th>
                  <th className="text-center py-2 px-3 text-slate-500 font-medium">Overall</th>
                  <th className="text-center py-2 px-3 text-green-500 font-medium">Positive</th>
                  <th className="text-center py-2 px-3 text-yellow-500 font-medium">Neutral</th>
                  <th className="text-center py-2 px-3 text-red-500 font-medium">Negative</th>
                </tr>
              </thead>
              <tbody>
                {sentimentPreservation.overall.map((m) => (
                  <tr key={m.method} className={`border-b border-border/50 ${m.best ? "bg-primary/5" : ""}`}>
                    <td className="py-3 px-3 font-semibold text-slate-200">
                      {m.method}
                      {m.best && <span className="ml-2 text-[9px] px-1.5 py-0.5 rounded bg-primary/20 text-primary-light">Proposed</span>}
                    </td>
                    <td className="py-3 px-3 text-center font-mono font-bold text-slate-200">{m.rate}%</td>
                    <td className="py-3 px-3 text-center font-mono text-green-400">{m.positive}%</td>
                    <td className="py-3 px-3 text-center font-mono text-yellow-400">{m.neutral}%</td>
                    <td className="py-3 px-3 text-center font-mono text-red-400">{m.negative}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="mt-3 bg-surface rounded-xl p-3">
            <p className="text-[11px] text-slate-400 leading-relaxed">
              <span className="font-semibold text-slate-300">Key insight:</span> Overall preservation is similar across methods (88–89%), but per-class rates diverge significantly.
              Google Translate outperforms both LLMs on Neutral preservation (62.4% vs ~51–52%), while LLaMA achieves best Negative preservation (53.4%).
              The Positive class dominates the dataset, disproportionately inflating aggregate metrics.
            </p>
          </div>
        </motion.div>
      )}

      {/* Semantic Alignment — LaBSE + Mann-Whitney U */}
      {subStep >= 2 && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 rounded-xl bg-blue-500/20 flex items-center justify-center">
              <TrendingUp className="w-5 h-5 text-blue-400" />
            </div>
            <div>
              <h3 className="text-sm font-semibold">Semantic Alignment (LaBSE)</h3>
              <p className="text-[10px] text-slate-500">Cosine similarity between Taglish source and English translation embeddings</p>
            </div>
          </div>

          <div className="grid md:grid-cols-3 gap-3 mb-4">
            <div className="bg-surface rounded-xl p-4 text-center">
              <p className="text-[10px] text-slate-500">Mean Cosine (Gemma)</p>
              <p className="text-xl font-bold text-primary-light font-mono">{semanticAlignment.gemma.mean}</p>
              <p className="text-[10px] text-slate-500">SD = {semanticAlignment.gemma.sd}</p>
            </div>
            <div className="bg-surface rounded-xl p-4 text-center">
              <p className="text-[10px] text-slate-500">Preserved Pairs</p>
              <p className="text-xl font-bold text-green-400 font-mono">{semanticAlignment.preserved.mean}</p>
              <p className="text-[10px] text-slate-500">Higher similarity</p>
            </div>
            <div className="bg-surface rounded-xl p-4 text-center">
              <p className="text-[10px] text-slate-500">Shifted Pairs</p>
              <p className="text-xl font-bold text-red-400 font-mono">{semanticAlignment.shifted.mean}</p>
              <p className="text-[10px] text-slate-500">Lower similarity</p>
            </div>
          </div>

          {/* Distribution visualization */}
          <div className="bg-surface rounded-xl p-4 mb-4">
            <p className="text-[10px] text-slate-500 mb-3">Cosine Similarity Distribution (left-skewed, peak ~0.6–0.9)</p>
            <div className="relative h-8 bg-surface-elevated rounded-full overflow-hidden">
              <div className="absolute inset-0 bg-gradient-to-r from-red-500/20 via-yellow-500/20 to-green-500/20" />
              {/* Preserved peak */}
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="absolute top-0 h-full w-1 bg-green-400"
                style={{ left: "76%" }}
              />
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 0.6 }}
                className="absolute -top-5 text-[9px] text-green-400 font-mono"
                style={{ left: "74%" }}
              >
                preserved (0.763)
              </motion.div>
              {/* Shifted peak */}
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="absolute top-0 h-full w-1 bg-red-400"
                style={{ left: "73%" }}
              />
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 0.6 }}
                className="absolute -bottom-5 text-[9px] text-red-400 font-mono"
                style={{ left: "71%" }}
              >
                shifted (0.732)
              </motion.div>
            </div>
            <div className="flex justify-between text-[9px] text-slate-600 mt-6 font-mono">
              <span>0.0</span><span>0.3</span><span>0.6</span><span>0.9</span><span>1.0</span>
            </div>
          </div>

          {/* Mann-Whitney U Test */}
          <div className="bg-surface rounded-xl p-4 border border-blue-500/20">
            <p className="text-[10px] text-slate-500 mb-2 font-semibold">Mann-Whitney U Test</p>
            <div className="flex items-center gap-4 text-xs font-mono">
              <span className="text-slate-400">U = <span className="text-slate-200">{semanticAlignment.mannWhitney.U.toLocaleString()}</span></span>
              <span className="text-slate-400">p <span className="text-green-400">{semanticAlignment.mannWhitney.p}</span></span>
              <span className="text-[10px] px-2 py-0.5 rounded bg-green-500/20 text-green-400 font-semibold">Highly Significant</span>
            </div>
            <p className="text-[11px] text-slate-400 mt-2 leading-relaxed">
              Higher semantic alignment is a <span className="text-slate-200 font-semibold">necessary, though not sufficient</span> condition
              for sentiment preservation. Preserved pairs peak at ~0.8 cosine similarity vs ~0.75 for shifted pairs.
            </p>
          </div>
        </motion.div>
      )}

      {/* Failure Mode Analysis */}
      {subStep >= 3 && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 rounded-xl bg-red-500/20 flex items-center justify-center">
              <AlertTriangle className="w-5 h-5 text-red-400" />
            </div>
            <div>
              <h3 className="text-sm font-semibold">Failure Mode Analysis</h3>
              <p className="text-[10px] text-slate-500">Why high semantic similarity doesn't guarantee sentiment preservation</p>
            </div>
          </div>

          <div className="space-y-3">
            {failureModes.map((f, i) => (
              <motion.div
                key={f.mode}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.2 * i }}
                className="bg-surface rounded-xl p-4 border border-border"
              >
                <div className="flex items-center gap-3 mb-2">
                  <div className={`w-2 h-8 rounded-full ${
                    f.severity === "high" ? "bg-red-500" : "bg-yellow-500"
                  }`} />
                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <p className="text-sm font-semibold">{f.mode}</p>
                      <span className={`text-[9px] px-1.5 py-0.5 rounded font-semibold ${
                        f.severity === "high" ? "bg-red-500/20 text-red-400" : "bg-yellow-500/20 text-yellow-400"
                      }`}>{f.severity}</span>
                    </div>
                    <p className="text-[11px] text-slate-400 leading-relaxed mt-1">{f.desc}</p>
                  </div>
                </div>
                <div className="ml-5 bg-surface-elevated rounded-lg p-2 font-mono text-[11px] text-slate-500">
                  <span className="text-slate-400">Example:</span> {f.example}
                </div>
              </motion.div>
            ))}
          </div>
        </motion.div>
      )}

      {/* Shift Direction Summary */}
      {subStep >= 4 && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6"
        >
          <h3 className="text-sm font-semibold mb-4">Most Common Sentiment Shifts</h3>
          <div className="space-y-3">
            {sentimentPreservation.shiftPatterns.map((sp) => (
              <div key={`${sp.from}-${sp.to}`} className="bg-surface rounded-xl p-4 flex items-center gap-4">
                <div className="flex items-center gap-2 shrink-0">
                  <span className={`text-[10px] px-2 py-0.5 rounded font-semibold ${
                    sp.from === "Neutral" ? "bg-yellow-500/20 text-yellow-400" : "bg-red-500/20 text-red-400"
                  }`}>{sp.from}</span>
                  <ArrowRight className="w-3 h-3 text-slate-600" />
                  <span className="text-[10px] px-2 py-0.5 rounded font-semibold bg-green-500/20 text-green-400">{sp.to}</span>
                </div>
                <div className="flex-1">
                  <p className="text-xs text-slate-300">{sp.desc}</p>
                </div>
                <span className="text-sm font-bold font-mono text-slate-300">n = {sp.count}</span>
              </div>
            ))}
          </div>
          <p className="text-[11px] text-slate-500 mt-3 text-center">
            The pronounced positivity bias reflects the structural absence of English pragmatic downgraders —
            neutral observations and nuanced complaints are misinterpreted as positive assertions.
          </p>
        </motion.div>
      )}

      {subStep >= 4 && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="bg-primary/10 border border-primary/30 rounded-xl p-4 text-center"
        >
          <CheckCircle className="w-5 h-5 text-primary mx-auto mb-2" />
          <p className="text-sm text-primary-light font-semibold">
            The primary challenge is no longer basic semantic mapping — it's preserving subtle affective pragmatics across linguistic boundaries.
          </p>
        </motion.div>
      )}
    </motion.div>
  )
}
