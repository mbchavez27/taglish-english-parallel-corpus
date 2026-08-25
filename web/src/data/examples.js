// Curated cross-method comparison examples pulled from 03-analysis outputs.
// Sentiment labels come from the XLM-RoBERTa classifier; cosine from LaBSE.
export const comparisonExamples = [
  {
    id: 'medyo-malaki',
    taglish: 'Medyo malaki lang sa kanya pero keri pa rin ,',
    gloss: '"A bit too big on them but it still works / is still fine."',
    gemma: {
      translation: "It's a bit too big for them, but it still works.",
      cosine: 0.697,
      tlSentiment: 'positive',
      enSentiment: 'positive',
      preserved: true,
    },
    llama: {
      translation: "It's a bit big on them but it's still okay.",
      cosine: 0.767,
      tlSentiment: 'positive',
      enSentiment: 'negative',
      preserved: false,
    },
    google: {
      translation: "It's a bit big for her but it's still pretty,",
      cosine: 0.92,
      tlSentiment: 'positive',
      enSentiment: 'positive',
      preserved: true,
    },
    insight:
      '"Keri pa rin" (still fine / keeping it anyway) carries a forgiving, positive stance. Llama reads "a bit big" literally and flips to negative — the pragmatic shrug is lost.',
  },
  {
    id: 'sulit-na-sulit',
    taglish:
      'sulit na sulit ang pera, budget friendly din ang ibang items.. what you see is what you get talaga',
    gloss: '"Totally worth the money; other items are budget-friendly too... WYSIWYG, for real."',
    gemma: {
      translation:
        "It's definitely worth the money, and some of the other items are budget-friendly too. What you see is really what you get.",
      cosine: 0.737,
      tlSentiment: 'neutral',
      enSentiment: 'positive',
      preserved: false,
    },
    llama: {
      translation:
        'The money is well-spent, and their other items are budget-friendly too. What you see is really what you get.',
      cosine: 0.774,
      tlSentiment: 'neutral',
      enSentiment: 'positive',
      preserved: false,
    },
    google: {
      translation:
        "it's worth the money, the other items are also budget friendly.. what you see is what you get really",
      cosine: 0.871,
      tlSentiment: 'neutral',
      enSentiment: 'positive',
      preserved: false,
    },
    insight:
      'All three inflate a descriptive statement into enthusiasm — classic over-translation. "Sulit na sulit" reads as factual value-assessment to XLM-R, but as praise to any English reader.',
  },
  {
    id: 'horay-suki',
    taglish:
      'Horay been ordering sa shop nyo po di kona mabilang kung pang ilan napo ito suki na ako dito.',
    gloss:
      '"Hooray, been ordering from your shop — lost count which number this is, I\'m a regular here."',
    gemma: {
      translation:
        "I've been ordering from your shop so many times I've lost count; I'm a regular customer here!",
      cosine: 0.644,
      tlSentiment: 'negative',
      enSentiment: 'neutral',
      preserved: false,
    },
    llama: {
      translation:
        "I've been ordering from your shop so many times, I've lost count - I'm already a regular customer here.",
      cosine: 0.646,
      tlSentiment: 'negative',
      enSentiment: 'negative',
      preserved: true,
    },
    google: {
      translation:
        "I've been ordering from your shop, I can't count how many times I've had it, I'm sick of it.",
      cosine: 0.727,
      tlSentiment: 'negative',
      enSentiment: 'negative',
      preserved: true,
    },
    insight:
      'A loyal-customer flex ("suki na ako!") misread as complaint by all models. Google goes further — "sick of it" — hallucinating frustration that is not there at all.',
  },
]
