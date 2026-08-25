import { motion } from 'framer-motion'
import { ChevronLeft, ChevronRight, RotateCcw } from 'lucide-react'
import { usePipelineStore } from '../store/pipeline'
const STEPS = [
  { id: "collection", label: "Collect" },
  { id: "splitting", label: "Split" },
  { id: "detection", label: "Detect" },
  { id: "translation", label: "Translate" },
  { id: "alignment", label: "Align" },
]

function ProgressBar({ currentPhase }) {
  const currentIdx = STEPS.findIndex((s) => s.id === currentPhase)
  const progress = currentIdx >= 0 ? ((currentIdx + 1) / STEPS.length) * 100 : 0

  return (
    <div className="sticky top-0 z-50 bg-surface/80 backdrop-blur-md border-b border-border px-6 py-3">
      <div className="max-w-5xl mx-auto">
        <div className="flex items-center justify-between mb-2">
          {STEPS.map((step, i) => {
            const isActive = i === currentIdx
            const isDone = i < currentIdx
            return (
              <div key={step.id} className="flex items-center">
                <div className={`flex items-center gap-2 ${isActive ? "text-primary-light" : isDone ? "text-primary" : "text-slate-500"}`}>
                  <div className={`w-7 h-7 rounded-full flex items-center justify-center text-[10px] font-bold ${
                    isActive ? "bg-primary text-surface" : isDone ? "bg-primary/20 text-primary" : "bg-surface-elevated text-slate-500"
                  }`}>
                    {isDone ? "✓" : i + 1}
                  </div>
                  <span className="text-xs font-semibold hidden sm:inline">{step.label}</span>
                </div>
                {i < STEPS.length - 1 && (
                  <ChevronRight className="w-3 h-3 text-slate-600 mx-2" />
                )}
              </div>
            )
          })}
        </div>
        <div className="h-1 bg-surface-elevated rounded-full overflow-hidden">
          <motion.div
            className="h-full bg-primary rounded-full"
            initial={{ width: 0 }}
            animate={{ width: `${progress}%` }}
            transition={{ duration: 0.5, ease: "easeOut" }}
          />
        </div>
      </div>
    </div>
  )
}

function BottomNav({ phase, onPrev, onNext, onReset }) {
  const isFirst = phase === "collection"
  const isLast = phase === "summary"

  return (
    <div className="sticky bottom-0 z-50 bg-surface/80 backdrop-blur-md border-t border-border px-6 py-3">
      <div className="max-w-5xl mx-auto flex items-center justify-between">
        {isFirst ? (
          <button onClick={onReset} className="flex items-center gap-2 text-sm text-slate-400 hover:text-slate-200 transition-colors">
            <RotateCcw className="w-4 h-4" /> Start Over
          </button>
        ) : (
          <button onClick={onPrev} className="flex items-center gap-2 text-sm text-slate-400 hover:text-slate-200 transition-colors">
            <ChevronLeft className="w-4 h-4" /> Previous
          </button>
        )}

        {!isLast ? (
          <button onClick={onNext} className="flex items-center gap-2 text-sm font-semibold px-4 py-2 rounded-xl bg-primary text-surface hover:bg-primary-light transition-colors">
            Next Step <ChevronRight className="w-4 h-4" />
          </button>
        ) : (
          <button onClick={onReset} className="flex items-center gap-2 text-sm font-semibold px-4 py-2 rounded-xl bg-primary text-surface hover:bg-primary-light transition-colors">
            Start Over <RotateCcw className="w-4 h-4" />
          </button>
        )}
      </div>
    </div>
  )
}

export default function StageLayout({ phase, children }) {
  const nextPhase = usePipelineStore((s) => s.nextPhase)
  const prevPhase = usePipelineStore((s) => s.prevPhase)
  const reset = usePipelineStore((s) => s.reset)

  const isStart = phase === "start"

  return (
    <motion.div
      initial={{ opacity: 0, x: 40 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: -40 }}
      transition={{ duration: 0.4, ease: "easeOut" }}
      className="min-h-screen flex flex-col"
    >
      {!isStart && <ProgressBar currentPhase={phase} />}
      <div className="flex-1 px-6 pt-12 pb-20">
        <div className="max-w-5xl mx-auto">
          {children}
        </div>
      </div>
      {!isStart && <BottomNav phase={phase} onPrev={prevPhase} onNext={nextPhase} onReset={reset} />}
    </motion.div>
  )
}
