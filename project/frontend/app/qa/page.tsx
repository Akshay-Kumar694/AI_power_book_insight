'use client'

import { useState } from 'react'

type AnswerPayload = {
  question: string
  answer: string
  sources: Array<{ book_id: number; chunk_index: number }>
}

export default function QaPage() {
  const [question, setQuestion] = useState('')
  const [response, setResponse] = useState<AnswerPayload | null>(null)
  const [running, setRunning] = useState(false)

  const askQuestion = async () => {
    setRunning(true)
    const res = await fetch('http://localhost:8000/api/books/query/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question }),
    })
    const data = await res.json()
    setResponse(data)
    setRunning(false)
  }

  return (
    <main>
      <div className="mb-8 flex items-center justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.3em] text-slate-400">Question & Answer</p>
          <h1 className="mt-2 text-4xl font-semibold text-white">Ask about your books</h1>
        </div>
        <a href="/" className="text-sky-400 hover:text-sky-300">Back to Dashboard</a>
      </div>

      <div className="space-y-4 rounded-3xl border border-slate-800 bg-slate-900 p-6 shadow-xl shadow-slate-950/20">
        <textarea
          rows={5}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask something like: What genre is this book? Or recommend a similar book."
          className="w-full rounded-2xl border border-slate-700 bg-slate-950 p-4 text-slate-100 focus:border-sky-500 focus:outline-none"
        />
        <button
          disabled={!question || running}
          onClick={askQuestion}
          className="rounded-2xl bg-sky-500 px-6 py-3 font-semibold text-slate-950 disabled:cursor-not-allowed disabled:opacity-60 hover:bg-sky-400"
        >
          {running ? 'Thinking...' : 'Get Answer'}
        </button>
      </div>

      {response && (
        <section className="mt-8 rounded-3xl border border-slate-800 bg-slate-900 p-6 shadow-xl shadow-slate-950/20">
          <h2 className="text-2xl font-semibold text-white">Answer</h2>
          <p className="mt-4 text-slate-200 whitespace-pre-line">{response.answer}</p>
          <div className="mt-6 space-y-2 text-sm text-slate-400">
            <div>Sources:</div>
            {response.sources.length === 0 ? (
              <p>No source chunks were identified.</p>
            ) : (
              response.sources.map((source, index) => (
                <p key={index}>Book {source.book_id} — chunk {source.chunk_index}</p>
              ))
            )}
          </div>
        </section>
      )}
    </main>
  )
}
