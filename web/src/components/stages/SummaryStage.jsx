import { motion } from 'framer-motion'
import { CheckCircle, TrendingUp, Globe, BarChart3, ArrowRight } from 'lucide-react'
import { usePipelineStore } from '../../store/pipeline'

const container = { hidden: {}, show: { transition: { staggerChildren: 0.2 } } }
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0, transition: { duration: 0.5 } } }

const findings = [
  "78.8% of Philippine e-commerce reviews contain Taglish code-switching",
  "Gemma achieves 87.2% sentiment alignment accuracy with human annotations",
  "LaBSE cosine similarity of 0.87 validates semantic consistency",
  "Negation flip remains the primary failure mode (5.7% of cases)",
  "Sentiment-preserving prompts significantly improve translation quality",
]

const finalStats = [
  { label: "Raw Reviews", value: "60,883", icon: Globe },
  { label: "Cleaned", value: "56,026", icon: CheckCircle },
  { label: "Taglish Sentences", value: "49,139", icon: BarChart3 },
  { label: "Validated Pairs", value: "2,184", icon: TrendingUp },
]

export default function SummaryStage() {
  const reset = usePipelineStore((s) => s.reset)

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="text-center mb-12">
        <div className="w-16 h-16 rounded-2xl bg-primary/20 flex items-center justify-center mx-auto mb-4">
          <CheckCircle className="w-8 h-8 text-primary-light" />
        </div>
        <h2 className="text-3xl font-bold mb-2 bg-gradient-to-r from-primary-light to-primary bg-clip-text text-transparent">
          Pipeline Complete
        </h2>
        <p className="text-slate-400 max-w-xl mx-auto">
          From raw e-commerce reviews to validated Taglish sentiment alignment.
        </p>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        {finalStats.map((s) => (
          <div key={s.label} className="bg-surface-elevated rounded-2xl border border-border p-4 text-center">
            <s.icon className="w-5 h-5 text-primary mx-auto mb-2" />
            <p className="text-xl font-bold text-primary-light">{s.value}</p>
            <p className="text-[10px] text-slate-500">{s.label}</p>
          </div>
        ))}
      </motion.div>

      <motion.div variants={item} className="bg-surface-elevated rounded-2xl border border-border p-6 mb-8">
        <h3 className="text-sm font-semibold mb-4">Key Research Findings</h3>
        <div className="space-y-3">
          {findings.map((f, i) => (
            <div key={i} className="flex gap-3 items-start">
              <div className="w-6 h-6 rounded-lg bg-amber-500/20 flex items-center justify-center shrink-0 mt-0.5">
                <span className="text-[10px] font-bold text-amber-400">{i + 1}</span>
              </div>
              <p className="text-sm text-slate-300">{f}</p>
            </div>
          ))}
        </div>
      </motion.div>

      <motion.div variants={item} className="text-center">
        <button
          onClick={reset}
          className="inline-flex items-center gap-2 text-sm font-semibold px-6 py-3 rounded-2xl bg-gradient-to-r from-primary-light to-primary text-surface hover:from-primary hover:to-primary-dark transition-all shadow-lg shadow-primary/20"
        >
          Start Over <ArrowRight className="w-4 h-4" />
        </button>
      </motion.div>
    </motion.div>
  )
}
