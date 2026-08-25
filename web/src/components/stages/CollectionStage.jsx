import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Database, Globe, ShoppingCart, Code, CheckCircle } from 'lucide-react'

const container = { hidden: {}, show: { transition: { staggerChildren: 0.2 } } }
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0, transition: { duration: 0.5 } } }

const sources = [
  { name: "Shopee", type: "Marketplace", icon: ShoppingCart, reviews: "32,104", color: "orange" },
  { name: "Lazada", type: "Marketplace", icon: ShoppingCart, reviews: "23,922", color: "blue" },
]

const tools = [
  { name: "Python 3.11", purpose: "Core scraping language" },
  { name: "BeautifulSoup4", purpose: "HTML parsing" },
  { name: "Requests", purpose: "HTTP client" },
  { name: "Pandas", purpose: "Data manipulation" },
]

export default function CollectionStage() {
  const [subStep, setSubStep] = useState(0)

  useEffect(() => {
    const timers = [
      setTimeout(() => setSubStep(1), 800),
      setTimeout(() => setSubStep(2), 1800),
      setTimeout(() => setSubStep(3), 2800),
    ]
    return () => timers.forEach(clearTimeout)
  }, [])

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-8">
        <p className="text-xs font-semibold text-primary uppercase tracking-widest mb-2">Step 1</p>
        <h2 className="text-3xl font-bold mb-2">Data Collection</h2>
        <p className="text-slate-400 max-w-xl">Scraping product reviews from Philippine e-commerce platforms.</p>
      </motion.div>

      <div className="grid md:grid-cols-2 gap-6 mb-8">
        {sources.map((src, i) => (
          <motion.div
            key={src.name}
            variants={item}
            className="bg-surface-elevated rounded-2xl border border-border p-6"
          >
            <div className="flex items-center gap-3 mb-4">
              <div className={`w-10 h-10 rounded-xl bg-${src.color}-500/20 flex items-center justify-center`}>
                <src.icon className={`w-5 h-5 text-${src.color}-400`} />
              </div>
              <div>
                <h3 className="text-sm font-semibold">{src.name}</h3>
                <p className="text-[10px] text-slate-500">{src.type}</p>
              </div>
            </div>
            <div className="bg-surface rounded-xl p-3">
              <p className="text-[10px] text-slate-500">Reviews Scraped</p>
              <p className="text-lg font-bold text-slate-200">{src.reviews}</p>
            </div>
          </motion.div>
        ))}
      </div>

      {subStep >= 1 && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 rounded-xl bg-green-500/20 flex items-center justify-center">
              <Code className="w-5 h-5 text-green-400" />
            </div>
            <h3 className="text-sm font-semibold">Scraping Tools</h3>
          </div>
          <div className="bg-surface rounded-xl p-4 font-mono text-xs space-y-1">
            {tools.map((t, i) => (
              <div key={t.name} className="flex gap-2">
                <span className="text-green-400">$</span>
                <span className="text-slate-400">{t.name}</span>
                <span className="text-slate-600">—</span>
                <span className="text-slate-500">{t.purpose}</span>
              </div>
            ))}
          </div>
        </motion.div>
      )}

      {subStep >= 2 && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-surface-elevated rounded-2xl border border-border p-6 mb-6"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 rounded-xl bg-blue-500/20 flex items-center justify-center">
              <Database className="w-5 h-5 text-blue-400" />
            </div>
            <h3 className="text-sm font-semibold">Raw Dataset</h3>
          </div>
          <div className="grid grid-cols-3 gap-3">
            {[
              { label: "Total Reviews", value: "60,883" },
              { label: "Unique Products", value: "2,419" },
              { label: "Languages", value: "Taglish, Tagalog, English" },
            ].map((s) => (
              <div key={s.label} className="bg-surface rounded-xl p-3 text-center">
                <p className="text-[10px] text-slate-500">{s.label}</p>
                <p className="text-sm font-bold text-slate-200">{s.value}</p>
              </div>
            ))}
          </div>
        </motion.div>
      )}

      {subStep >= 3 && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="bg-primary/10 border border-primary/30 rounded-xl p-4 text-center"
        >
          <CheckCircle className="w-5 h-5 text-primary mx-auto mb-2" />
          <p className="text-sm text-primary-light font-semibold">60,883 raw reviews collected. Ready for cleaning.</p>
        </motion.div>
      )}
    </motion.div>
  )
}
