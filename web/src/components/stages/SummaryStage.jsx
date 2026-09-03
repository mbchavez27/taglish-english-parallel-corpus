import { motion } from 'framer-motion'
import { CheckCircle, TrendingUp, Globe, BarChart3, ArrowRight, AlertTriangle, BookOpen } from 'lucide-react'
import { usePipelineStore } from '../../store/pipeline'

const container = { hidden: {}, show: { transition: { staggerChildren: 0.2 } } }
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0, transition: { duration: 0.5 } } }

const findings = [
  {
    icon: Globe,
    color: "purple",
    text: "78.8% of Philippine e-commerce reviews contain Taglish — code-switching is the dominant communication pattern, not the exception.",
  },
  {
    icon: BarChart3,
    color: "green",
    text: "89.0% overall sentiment preservation, but per-class rates diverge: 96.9% Positive, 51.2% Neutral, 47.8% Negative.",
  },
  {
    icon: TrendingUp,
    color: "blue",
    text: "Semantic alignment (LaBSE cosine = 0.760) is necessary but not sufficient for sentiment preservation — high similarity doesn't guarantee affective fidelity.",
  },
  {
    icon: AlertTriangle,
    color: "amber",
    text: "Intensifier loss is the primary failure mode: discourse markers like 'grabe' and 'sobrang' carry pragmatic force with no direct English equivalents.",
  },
  {
    icon: BookOpen,
    color: "red",
    text: "The positivity bias is structural: English lacks pragmatic downgraders, causing neutral and negative statements to be misinterpreted as positive.",
  },
]

const finalStats = [
  { label: "Raw Reviews", value: "60,883", icon: Globe },
  { label: "Cleaned Reviews", value: "56,026", icon: CheckCircle },
  { label: "Taglish Sentences", value: "49,139", icon: BarChart3 },
  { label: "Validated Pairs", value: "2,184", icon: TrendingUp },
]

const futureWork = [
  "Full corpus validation at scale (46,955 sentences remain unverified)",
  "Expansion to broader social media domains",
  "Aspect-level sentiment annotations",
  "Bidirectional translation mapping",
  "Fine-tuning NLLB-200 and mBART on the parallel corpus",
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
          From raw e-commerce reviews to a human-validated Taglish-English parallel corpus for affective alignment research.
        </p>
      </motion.div>

      {/* Pipeline Stats */}
      <motion.div variants={item} className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        {finalStats.map((s) => (
          <div key={s.label} className="bg-surface-elevated rounded-2xl border border-border p-4 text-center">
            <s.icon className="w-5 h-5 text-primary mx-auto mb-2" />
            <p className="text-xl font-bold text-primary-light">{s.value}</p>
            <p className="text-[10px] text-slate-500">{s.label}</p>
          </div>
        ))}
      </motion.div>

      {/* Key Findings */}
      <motion.div variants={item} className="bg-surface-elevated rounded-2xl border border-border p-6 mb-8">
        <h3 className="text-sm font-semibold mb-4">Key Research Findings</h3>
        <div className="space-y-4">
          {findings.map((f, i) => {
            const Icon = f.icon
            return (
              <div key={i} className="flex gap-3 items-start">
                <div className={`w-8 h-8 rounded-lg bg-${f.color}-500/20 flex items-center justify-center shrink-0 mt-0.5`}>
                  <Icon className={`w-4 h-4 text-${f.color}-400`} />
                </div>
                <p className="text-sm text-slate-300 leading-relaxed">{f.text}</p>
              </div>
            )
          })}
        </div>
      </motion.div>

      {/* Limitations */}
      <motion.div variants={item} className="bg-surface-elevated rounded-2xl border border-border p-6 mb-8">
        <h3 className="text-sm font-semibold mb-4">Limitations</h3>
        <div className="space-y-3 text-xs text-slate-400 leading-relaxed">
          <p>
            <span className="font-semibold text-slate-300">Domain skew:</span>{" "}
            Source text restricted to e-commerce, which inherently skews positive. Aggregate metrics are disproportionately weighted toward positive expressions.
          </p>
          <p>
            <span className="font-semibold text-slate-300">Validation scope:</span>{" "}
            Only 2,184 of 49,139 Taglish sentences were validated. Cross-lingual patterns should not be assumed to generalize to the broader unverified corpus.
          </p>
          <p>
            <span className="font-semibold text-slate-300">Classifier dependency:</span>{" "}
            XLM-RoBERTa's performance on informal Taglish slang is imperfect — some observed sentiment shifts may reflect model interpretation boundaries rather than true translation degradation.
          </p>
        </div>
      </motion.div>

      {/* Future Work */}
      <motion.div variants={item} className="bg-surface-elevated rounded-2xl border border-border p-6 mb-8">
        <h3 className="text-sm font-semibold mb-4">Future Work</h3>
        <div className="space-y-2">
          {futureWork.map((fw, i) => (
            <div key={i} className="flex gap-2 items-start">
              <span className="text-primary shrink-0 mt-0.5">→</span>
              <p className="text-xs text-slate-400 leading-relaxed">{fw}</p>
            </div>
          ))}
        </div>
      </motion.div>

      {/* Attribution */}
      <motion.div variants={item} className="text-center mb-8">
        <p className="text-[10px] text-slate-600">
          Max Benedict Chavez, Hannah Lee, Edwin Sadiarin Jr., Raphael Gonda — De La Salle University Manila
        </p>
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
