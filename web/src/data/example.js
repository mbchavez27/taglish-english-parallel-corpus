// The running example that travels through the whole pipeline stepper.
export const pipelineExample = {
  rawReview:
    'Sobrang ganda ng quality! 😊 Appearance: matte black Material Quality: okay naman ' +
    'Medyo malaki lang sa kanya pero keri pa rin. Check out https://shopee.ph/shop123 sulit!',
  cleanedReview:
    'Sobrang ganda ng quality! Medyo malaki lang sa kanya pero keri pa rin. Check out sulit!',
  sentence: 'Medyo malaki lang sa kanya pero keri pa rin ,',
  tokens: [
    { t: 'Medyo', lang: 'tl', tier: 1 },
    { t: 'malaki', lang: 'tl', tier: 1 },
    { t: 'lang', lang: 'tl', tier: 1 },
    { t: 'sa', lang: 'tl', tier: 1 },
    { t: 'kanya', lang: 'tl', tier: 1 },
    { t: 'pero', lang: 'tl', tier: 1 },
    { t: 'keri', lang: 'tl', tier: 2 },
    { t: 'pa', lang: 'tl', tier: 1 },
    { t: 'rin', lang: 'tl', tier: 1 },
  ],
  tlRatio: 0.7778,
  enRatio: 0.2222,
}

export const systemPromptRules = [
  'Preserve the original tone, sentiment, and intent exactly.',
  'Use singular "they/them" for gender-neutral Filipino pronouns (like "siya" or "niya").',
  'Translate naturally, not word-for-word — produce English a native speaker would say.',
  'Ensure the entire meaning is captured; do not omit details like measurements or secondary clauses.',
  'Do not explain, annotate, or add any text beyond the translation itself.',
  'If the input is already fully in English, return it unchanged.',
]

export const failureModes = [
  {
    title: 'Intensifier flattening',
    taglish: 'grabe, sobrang',
    body:
      'Discourse markers carry pragmatic force with no direct English equivalent. Models flatten them into generic modifiers — propositional content survives (high LaBSE), but the emotional framing is lost.',
  },
  {
    title: 'Cultural semantic shift',
    taglish: 'budol → "scam"',
    body:
      'In e-commerce, budol means an impulsive buy that turns out highly satisfying. Literal MT maps it to scam via budol-budol — polarity completely inverted.',
  },
  {
    title: 'Morphological hallucination',
    taglish: 'pina-ship → "pineapple"',
    body:
      'Novel affixed forms (pina-ship, "had it shipped") are treated as named entities by NMT engines — pina becomes "pineapple", mapa becomes "map".',
  },
  {
    title: 'Positivity inflation',
    taglish: 'neutral → positive (n=72)',
    body:
      'The most frequent shift. English lacks the pragmatic downgraders of Taglish, so neutral observations and nuanced complaints get misread as definitive positive assertions.',
  },
]
