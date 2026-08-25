export const comparisonExamplesB = [
  {
    id: 'order-ulit',
    taglish: 'Order ako ulit next time.',
    gloss: '"I\'ll order again next time."',
    gemma: {
      translation: "I'll order again next time.",
      cosine: 0.949,
      tlSentiment: 'neutral',
      enSentiment: 'neutral',
      preserved: true,
    },
    llama: {
      translation: "I'll order from them again next time.",
      cosine: 0.837,
      tlSentiment: 'neutral',
      enSentiment: 'positive',
      preserved: false,
    },
    google: {
      translation: 'I will order again next time.',
      cosine: 0.942,
      tlSentiment: 'neutral',
      enSentiment: 'neutral',
      preserved: true,
    },
    insight:
      'A minimal repeat-purchase intent. Llama adds warmth ("from them") that nudges XLM-R to Positive — tiny lexical choices move affective labels even in five-word sentences.',
  },
  {
    id: 'wlang-comment',
    taglish: 'wlang comment na masama with box patu goods ang bilis ng shipping',
    gloss: '"No bad comments — came with the box, goods are fine, shipping was fast."',
    gemma: {
      translation: 'No complaints. It came with the box and is in good condition. Shipping was fast.',
      cosine: 0.626,
      tlSentiment: 'negative',
      enSentiment: 'positive',
      preserved: false,
    },
    llama: {
      translation:
        'No negative comments, the box and goods are fine, and the shipping is really fast.',
      cosine: 0.716,
      tlSentiment: 'negative',
      enSentiment: 'positive',
      preserved: false,
    },
    google: {
      translation: 'wlang comment that the speed of shipping is bad with box patu goods',
      cosine: 0.852,
      tlSentiment: 'negative',
      enSentiment: 'negative',
      preserved: true,
    },
    insight:
      'Both LLMs clean up messy syntax into fluent praise, flipping Negative→Positive. Google keeps the garbled surface form (high LaBSE!) while producing barely-readable English: the fluency vs. fidelity trade-off made visible.',
  },
  {
    id: 'allowance',
    taglish: 'May allowance pa konti, pero di malaki tingnan, sakto lang.',
    gloss: '"There\'s still a bit of extra room, but it doesn\'t look too big — just right."',
    gemma: {
      translation:
        "There's still a bit of extra room, but it doesn't look too big; it's just right.",
      cosine: 0.733,
      tlSentiment: 'neutral',
      enSentiment: 'positive',
      preserved: false,
    },
    llama: {
      translation: "I still have a little allowance left, but it's not a lot, just enough.",
      cosine: 0.803,
      tlSentiment: 'neutral',
      enSentiment: 'neutral',
      preserved: true,
    },
    google: {
      translation: "There is still a little allowance, but it doesn't look big, it's just right.",
      cosine: 0.853,
      tlSentiment: 'neutral',
      enSentiment: 'neutral',
      preserved: true,
    },
    insight:
      'A neutral sizing observation. Gemma renders it warmly ("just right"), tripping the classifier into Positive — evidence that naturalness itself can shift perceived sentiment.',
  },
]
