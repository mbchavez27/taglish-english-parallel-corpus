export const pipelineSteps = [
  {
    id: "collection",
    label: "Data Collection",
    icon: "Database",
    description: "Scraping product reviews from Philippine e-commerce platforms.",
    color: "blue",
    stats: [
      { label: "Raw Reviews", value: "60,883" },
      { label: "After Cleaning", value: "56,026" },
      { label: "Char Range", value: "3–1,000" },
    ],
  },
  {
    id: "splitting",
    label: "Sentence Splitting",
    icon: "Scissors",
    description: "NLTK sentence tokenization with 5–25 word count filter.",
    color: "teal",
    stats: [
      { label: "Input Reviews", value: "56,026" },
      { label: "Unique Sentences", value: "62,366" },
      { label: "Word Filter", value: "5–25" },
    ],
  },
  {
    id: "detection",
    label: "Taglish Detection",
    icon: "Languages",
    description: "3-tier token-level classification for code-switched sentences.",
    color: "purple",
    stats: [
      { label: "Taglish Found", value: "49,139" },
      { label: "Detection Rate", value: "78.8%" },
      { label: "Mean TL Ratio", value: "0.53" },
    ],
  },
  {
    id: "translation",
    label: "Translation",
    icon: "ArrowRightLeft",
    description: "Machine-proposed, human-validated translation workflow.",
    color: "amber",
    stats: [
      { label: "Translated", value: "2,500" },
      { label: "Validated", value: "2,184" },
      { label: "Accepted", value: "99.6%" },
    ],
  },
  {
    id: "alignment",
    label: "Alignment Analysis",
    icon: "BarChart3",
    description: "Semantic (LaBSE) and sentiment (XLM-RoBERTa) alignment scoring.",
    color: "green",
    stats: [
      { label: "LaBSE Mean", value: "0.760" },
      { label: "Sentiment Preserved", value: "89.0%" },
      { label: "Methods Compared", value: "3" },
    ],
  },
]

export const sentimentPreservation = {
  overall: [
    { method: "Gemma 4 31B", rate: 89.0, positive: 96.9, neutral: 51.2, negative: 47.8, best: true },
    { method: "LLaMA 3.3 70B", rate: 88.6, positive: 95.8, neutral: 52.2, negative: 53.4, best: false },
    { method: "Google Translate", rate: 88.1, positive: 95.1, neutral: 62.4, negative: 41.6, best: false },
  ],
  shiftPatterns: [
    { from: "Neutral", to: "Positive", count: 72, desc: "Over-translation of satisfaction" },
    { from: "Negative", to: "Positive", count: 61, desc: "Intensifier loss flattens complaints" },
  ],
}

export const failureModes = [
  {
    mode: "Intensifier Loss",
    severity: "high",
    desc: "Discourse markers (grabe, sobrang) carry pragmatic force with no direct English equivalents. Models flatten these into generic modifiers — high LaBSE similarity but lost pragmatic framing.",
    example: "Ang Ganda malaki sya... → It's beautiful, but it's a bit too big",
  },
  {
    mode: "Over-Translation",
    severity: "high",
    desc: "Neutral, descriptive Taglish statements conveying satisfaction get inflated into unwarranted positive sentiment. Consumers acknowledge receipt without emotional markers, yet translations default to promotional register.",
    example: "Tama lang yung size... → The size is just right! (POSITIVE)",
  },
  {
    mode: "Positivity Bias",
    severity: "medium",
    desc: "Structural absence of English pragmatic downgraders causes neutral observations and nuanced complaints to be misinterpreted as positive assertions. Most frequent shift: Neutral→Positive (n=72).",
    example: "Will order again ng marami pa → I'll order more again! (POSITIVE)",
  },
  {
    mode: "Hedging Marker Flattening",
    severity: "medium",
    desc: "Filipino particles (naman, raw, pala) indicate nuanced stance but are stripped during translation. These structural markers carry the user's true sentiment orientation.",
    example: "Medyo malaki lang siya... → It's a bit big... (loses 'lang' hedging)",
  },
]

export const semanticAlignment = {
  gemma: { mean: 0.760, sd: 0.102 },
  preserved: { mean: 0.763 },
  shifted: { mean: 0.732 },
  mannWhitney: { U: 273896, p: "< 0.0001", significant: true },
}
