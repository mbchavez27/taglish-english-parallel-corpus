import Stepper from './components/Stepper.jsx'
import Funnel from './components/Funnel.jsx'
import ModelComparison from './components/ModelComparison.jsx'
import Results from './components/Results.jsx'

export default function App() {
  return (
    <>
      <header className="site">
        <span className="tagchip">AILRC 2026 · DLSU</span>
        <h1>Taglish → English: Where Does the Feeling Go?</h1>
        <p className="sub">
          A visual walkthrough of our machine-proposed, human-validated Taglish-English parallel
          corpus pipeline — from raw e-commerce reviews to cross-lingual sentiment alignment across
          Gemma 4 31B, Llama 3.3 70B, and Google Translate.
        </p>
      </header>
      <Stepper />
      <Funnel />
      <ModelComparison />
      <Results />
      <footer className="site">
        Data: 02-preprocessing &amp; 03-analysis outputs · Chavez, Lee, Sadiarin Jr., Gonda — De La
        Salle University Manila. Sentiment labels via XLM-RoBERTa; semantic scores via LaBSE.
      </footer>
    </>
  )
}
