'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'

type Book = {
  id: number
  title: string
  author: string
  rating: string
  description: string
  summary: string
  genre: string
  recommendation_logic: string
  url: string
}

export default function BookDetailPage({ params }: { params: { id: string } }) {
  const [book, setBook] = useState<Book | null>(null)
  const [loading, setLoading] = useState(true)
  const router = useRouter()

  useEffect(() => {
    fetch(`http://localhost:8000/api/books/${params.id}/`)
      .then((res) => res.json())
      .then(setBook)
      .finally(() => setLoading(false))
  }, [params.id])

  return (
    <main>
      <button onClick={() => router.back()} className="mb-6 text-sky-400 hover:text-sky-300">
        ← Back
      </button>
      {loading ? (
        <p className="text-slate-400">Loading details...</p>
      ) : !book ? (
        <p className="text-slate-400">Book not found.</p>
      ) : (
        <article className="rounded-3xl border border-slate-800 bg-slate-900 p-8 shadow-xl shadow-slate-900/20">
          <h1 className="text-4xl font-semibold text-white">{book.title}</h1>
          <p className="mt-2 text-slate-400">{book.author}</p>
          <div className="mt-4 grid gap-4 lg:grid-cols-2">
            <div className="space-y-4">
              <div>
                <h2 className="text-sm uppercase tracking-[0.24em] text-slate-400">Genre</h2>
                <p className="mt-2 text-lg text-slate-100">{book.genre}</p>
              </div>
              <div>
                <h2 className="text-sm uppercase tracking-[0.24em] text-slate-400">Summary</h2>
                <p className="mt-2 text-slate-200">{book.summary}</p>
              </div>
              <div>
                <h2 className="text-sm uppercase tracking-[0.24em] text-slate-400">Recommendation</h2>
                <p className="mt-2 text-slate-200">{book.recommendation_logic}</p>
              </div>
            </div>
            <div className="space-y-4">
              <div>
                <h2 className="text-sm uppercase tracking-[0.24em] text-slate-400">Description</h2>
                <p className="mt-2 text-slate-200 whitespace-pre-line">{book.description || 'No description available.'}</p>
              </div>
              <div>
                <a href={book.url} target="_blank" rel="noreferrer" className="inline-flex rounded-lg bg-sky-500 px-4 py-3 text-sm font-semibold text-slate-950 hover:bg-sky-400">
                  View Source
                </a>
              </div>
            </div>
          </div>
        </article>
      )}
    </main>
  )
}
