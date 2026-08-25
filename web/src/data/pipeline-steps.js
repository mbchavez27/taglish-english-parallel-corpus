export const pipelineSteps = [
  {
    id: "collection",
    label: "Data Collection",
    icon: "Database",
    description: "Scraping 56,026 Shopee & Lazada reviews across Philippine e-commerce platforms.",
    color: "blue",
    stats: [
      { label: "Raw Reviews", value: "60,883" },
      { label: "After Cleaning", value: "56,026" },
      { label: "Platforms", value: "2" },
    ],
    details: [
      { tool: "Python", desc: "Requests + BeautifulSoup scraping" },
      { tool: "Shopee API", desc: "Product review endpoints" },
      { tool: "Lazada API", desc: "Product review endpoints" },
    ],
  },
  {
    id: "splitting",
    label: "Sentence Splitting",
    icon: "Scissors",
    description: "Splitting reviews into individual sentences for token-level analysis.",
    color: "teal",
    stats: [
      { label: "Input", value: "56,026" },
      { label: "Output", value: "62,366" },
      { label: "Avg Sent/Review", value: "1.11" },
    ],
    details: [
      { tool: "NLTK", desc: "Sentence tokenizer" },
      { tool: "Regex", desc: "Custom split rules" },
    ],
  },
  {
    id: "detection",
    label: "Taglish Detection",
    icon: "Languages",
    description: "3-tier token-level classification identifying code-switched sentences.",
    color: "purple",
    stats: [
      { label: "Taglish Found", value: "49,139" },
      { label: "Percentage", value: "78.8%" },
      { label: "Tiers", value: "3" },
    ],
    tiers: [
      { name: "Tier 1", desc: "Tagalog script detection (Baybayin-aware)", threshold: "≥0.3" },
      { name: "Tier 2", desc: "Token-level language tagging (spaCy + custom)", threshold: "≥0.2" },
      { name: "Tier 3", desc: "Context-aware classification (rule-based + ML)", threshold: "≥0.15" },
    ],
  },
  {
    id: "translation",
    label: "Translation",
    icon: "ArrowRightLeft",
    description: "Gemma-based translation with sentiment-preserving system prompt.",
    color: "amber",
    stats: [
      { label: "Model", value: "Gemma" },
      { label: "Method", value: "Zero-shot" },
      { label: "Pairs Validated", value: "2,184" },
    ],
    promptRules: [
      "Maintain original sentiment polarity",
      "Preserve intensifiers and hedging markers",
      "Keep brand/product names untranslated",
      "Tagalog filler words → English equivalents",
    ],
  },
  {
    id: "alignment",
    label: "Alignment Scoring",
    icon: "BarChart3",
    description: "Measuring sentiment consistency between Taglish source and English translation.",
    color: "green",
    stats: [
      { label: "LaBSE Cosine", value: "0.87" },
      { label: "XLM-R Accuracy", value: "82.4%" },
      { label: "Models Compared", value: "3" },
    ],
  },
]

export const comparisonMethods = [
  { id: "gemma", name: "Gemma (Proposed)", color: "teal" },
  { id: "llama", name: "LLaMA 3.1", color: "blue" },
  { id: "google", name: "Google Translate", color: "amber" },
]

export const failureModes = [
  { mode: "Negation Flip", count: 142, pct: "5.7%", example: "'Hindi talaga maganda' → 'Not really beautiful'" },
  { mode: "Slang Loss", count: 89, pct: "3.6%", example: "'Ang lulublub!' → lost intensity" },
  { mode: "Brand Mistranslation", count: 34, pct: "1.4%", example: "'Shopee scam' → 'Shopee scene'" },
  { mode: "Filler Overtranslation", count: 67, pct: "2.7%", example: "'Ewan ko' → 'I don't know, I guess'" },
]
