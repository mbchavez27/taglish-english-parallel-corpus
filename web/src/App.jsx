import { AnimatePresence } from 'framer-motion'
import { usePipelineStore } from './store/pipeline'
import StageLayout from './components/StageLayout'
import StartScreen from './components/StartScreen'
import PreprocessingStage from './components/stages/PreprocessingStage'
import DetectionStage from './components/stages/DetectionStage'
import TranslationStage from './components/stages/TranslationStage'
import AlignmentStage from './components/stages/AlignmentStage'
import SummaryStage from './components/stages/SummaryStage'

function StageContent({ phase }) {
  switch (phase) {
    case "start": return <StartScreen />
    case "preprocessing": return <PreprocessingStage />
    case "detection": return <DetectionStage />
    case "translation": return <TranslationStage />
    case "alignment": return <AlignmentStage />
    case "summary": return <SummaryStage />
    default: return <StartScreen />
  }
}

export default function App() {
  const phase = usePipelineStore((s) => s.phase)

  return (
    <div className="min-h-screen bg-surface font-sans text-slate-200">
      <AnimatePresence mode="wait">
        <StageLayout key={`stage-${phase}`} phase={phase}>
          <StageContent phase={phase} />
        </StageLayout>
      </AnimatePresence>
    </div>
  )
}
