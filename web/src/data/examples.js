export const examples = [
  {
    id: 1,
    taglish: "Medyo malaki lang siya pero sulit naman para sa quality",
    gloss: "It's a bit big actually but worth it for the quality",
    gemma: { sentiment: "Positive", score: 0.68, label: "POSITIVE" },
    llama: { sentiment: "Neutral", score: 0.12, label: "NEUTRAL" },
    google: { sentiment: "Positive", score: 0.55, label: "POSITIVE" },
  },
  {
    id: 2,
    taglish: "Sulit na sulit ang pagkain! Grabe ang sarap, patay na naman ako sa diet",
    gloss: "The food is really worth it! The taste is intense, my diet is dead again",
    gemma: { sentiment: "Positive", score: 0.82, label: "POSITIVE" },
    llama: { sentiment: "Positive", score: 0.71, label: "POSITIVE" },
    google: { sentiment: "Neutral", score: 0.08, label: "NEUTRAL" },
  },
  {
    id: 3,
    taglish: "HORAY SUKI! Dammit bad experience na naman, never buying again",
    gloss: "YAY regular customer! Dammit another bad experience, never buying again",
    gemma: { sentiment: "Negative", score: -0.75, label: "NEGATIVE" },
    llama: { sentiment: "Negative", score: -0.62, label: "NEGATIVE" },
    google: { sentiment: "Negative", score: -0.45, label: "NEGATIVE" },
  },
  {
    id: 4,
    taglish: "Order ulit ako next month kapag may sale. Sulit yung promo nila!",
    gloss: "I'll order again next month when there's a sale. Their promo is worth it!",
    gemma: { sentiment: "Positive", score: 0.73, label: "POSITIVE" },
    llama: { sentiment: "Positive", score: 0.65, label: "POSITIVE" },
    google: { sentiment: "Positive", score: 0.48, label: "POSITIVE" },
  },
  {
    id: 5,
    taglish: "Wlang comment. Sana mas okay next time yung packaging nila",
    gloss: "No comment. I hope their packaging is better next time",
    gemma: { sentiment: "Negative", score: -0.35, label: "NEGATIVE" },
    llama: { sentiment: "Neutral", score: 0.05, label: "NEUTRAL" },
    google: { sentiment: "Neutral", score: 0.10, label: "NEUTRAL" },
  },
  {
    id: 6,
    taglish: "Ang allowance ko lang pang-Grab food na lang talaga. Dami pa bills",
    gloss: "My allowance is just enough for Grab food. So many bills",
    gemma: { sentiment: "Negative", score: -0.42, label: "NEGATIVE" },
    llama: { sentiment: "Negative", score: -0.38, label: "NEGATIVE" },
    google: { sentiment: "Neutral", score: 0.02, label: "NEUTRAL" },
  },
]

export const headlineStats = [
  { label: "Taglish Sentences", value: "49,139", sub: "78.8% of corpus" },
  { label: "Gemma Accuracy", value: "87.2%", sub: "Sentiment alignment" },
  { label: "LaBSE Cosine", value: "0.87", sub: "Semantic similarity" },
  { label: "Validation Pairs", value: "2,184", sub: "Human-annotated" },
]
