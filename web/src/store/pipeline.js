import { create } from 'zustand'

const PHASE_ORDER = ["start", "collection", "splitting", "detection", "translation", "alignment", "summary"]

export const usePipelineStore = create((set) => ({
  phase: "start",
  isAnimating: false,

  setPhase: (phase) => set({ phase }),
  nextPhase: () => set((state) => {
    const idx = PHASE_ORDER.indexOf(state.phase)
    if (idx < PHASE_ORDER.length - 1) return { phase: PHASE_ORDER[idx + 1] }
    return {}
  }),
  prevPhase: () => set((state) => {
    const idx = PHASE_ORDER.indexOf(state.phase)
    if (idx > 0) return { phase: PHASE_ORDER[idx - 1] }
    return {}
  }),
  setIsAnimating: (v) => set({ isAnimating: v }),
  reset: () => set({ phase: "start" }),
}))
