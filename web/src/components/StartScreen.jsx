import { motion } from 'framer-motion'
import { Play, ArrowRight, Globe, Database, MessageSquare, Languages } from 'lucide-react'
import { usePipelineStore } from '../store/pipeline'
import { headlineStats, examples } from '../data/examples'

const container = { hidden: {}, show: { transition: { staggerChildren: 0.15 } } }
const item = { hidden: { opacity: 0, y: 20 }, show: { opacity: 1, y: 0, transition: { duration: 0.5 } } }

export default function StartScreen() {
  const setPhase = usePipelineStore((s) => s.setPhase)

  return (
    <motion.div
      variants={container}
      initial="hidden"
      animate="show"
      className="min-h-screen flex flex-col items-center justify-center px-6"
    >
      <motion.div variants={item} className="text-center mb-12">
        <div className="flex items-center justify-center gap-3 mb-4">
          <div className="w-12 h-12 rounded-2xl bg-primary/20 flex items-center justify-center">
            <Languages className="w-6 h-6 text-primary-light" />
          </div>
        </div>
        <h1 className="text-4xl md:text-5xl font-bold mb-4 bg-gradient-to-r from-primary-light to-primary bg-clip-text text-transparent">
          Taglish Sentiment Pipeline
        </h1>
        <p className="text-slate-400 max-w-xl mx-auto text-lg">
          A machine-proposed, human-validated Taglish-English parallel corpus for Philippine e-commerce alignment analysis
        </p>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-12 w-full max-w-3xl">
        {headlineStats.map((stat) => (
          <div key={stat.label} className="bg-surface-elevated rounded-2xl border border-border p-4 text-center">
            <p className="text-[10px] uppercase tracking-wider text-slate-500 mb-1">{stat.label}</p>
            <p className="text-xl font-bold text-primary-light">{stat.value}</p>
            <p className="text-[10px] text-slate-500">{stat.sub}</p>
          </div>
        ))}
      </motion.div>

      <motion.div variants={item} className="w-full max-w-3xl mb-8">
        <h2 className="text-sm font-semibold text-slate-400 mb-3 text-center uppercase tracking-wider">Sample Parallel Pairs</h2>
        <div className="grid gap-3">
          {examples.slice(0, 4).map((ex) => (
            <div key={ex.id} className="bg-surface-elevated rounded-xl border border-border p-4 flex items-center gap-4">
              <div className="w-8 h-8 rounded-lg bg-purple-500/20 flex items-center justify-center shrink-0">
                <MessageSquare className="w-4 h-4 text-purple-400" />
              </div>
              <div className="flex-1 min-w-0">
                <p className="font-mono text-sm text-slate-200 truncate">{ex.taglish}</p>
                <p className="text-xs text-slate-500 truncate">{ex.gloss}</p>
              </div>
              <div className="flex gap-2 shrink-0">
                <span className={`text-[10px] px-2 py-0.5 rounded font-semibold ${
                  ex.gemma.label === "POSITIVE" ? "bg-green-500/20 text-green-400" :
                  ex.gemma.label === "NEGATIVE" ? "bg-red-500/20 text-red-400" :
                  "bg-yellow-500/20 text-yellow-400"
                }`}>
                  {ex.gemma.label}
                </span>
                {ex.similarity && (
                  <span className="text-[10px] px-2 py-0.5 rounded bg-surface text-slate-500 font-mono">
                    cos={ex.similarity}
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      </motion.div>

      <motion.button
        variants={item}
        onClick={() => setPhase("preprocessing")}
        className="flex items-center gap-3 text-lg font-semibold px-8 py-4 rounded-2xl bg-gradient-to-r from-primary-light to-primary text-surface hover:from-primary hover:to-primary-dark transition-all shadow-lg shadow-primary/20"
      >
        <Play className="w-5 h-5" /> Enter Pipeline <ArrowRight className="w-5 h-5" />
      </motion.button>
    </motion.div>
  )
}
