'use client'

import { useEffect, useState } from 'react'
import BookCard from '../components/BookCard'

type Book = {
  id: number
  title: string
  author: string
  rating: string
  description: string
  url: string
  genre: string
}

export default function HomePage() {
  const [books, setBooks] = useState<Book[]>([])
  const [loading, setLoading] = useState(true)
  const [query, setQuery] = useState('')

  useEffect(() => {
    fetch('http://localhost:8000/api/books/')
      .then((res) => res.json())
      .then(setBooks)
      .finally(() => setLoading(false))
  }, [])

  const handleUpload = async () => {
    if (!query) return
    const response = await fetch('http://localhost:8000/api/books/upload/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query }),
    })
    const data = await response.json()
    setBooks((prev) => [data, ...prev])
    setQuery('')
  }

  return (
    <main>
      <header className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm uppercase tracking-[0.3em] text-slate-400">AI Book Platform</p>
          <h1 className="mt-2 text-4xl font-semibold text-white">Dashboard</h1>
          <p className="mt-2 max-w-2xl text-slate-300">Browse uploaded books, view insights, and ask questions over book content.</p>
        </div>
        <div className="flex flex-col gap-3 sm:flex-row">
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search a book title or paste OpenLibrary URL"
            className="w-full rounded-lg border border-slate-700 bg-slate-900 px-4 py-3 text-slate-100 focus:border-sky-500 focus:outline-none"
          />
          <button onClick={handleUpload} className="rounded-lg bg-sky-500 px-5 py-3 text-sm font-semibold text-slate-950 hover:bg-sky-400">
            Upload Book
          </button>
        </div>
      </header>

      <section>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-2xl font-semibold">Uploaded Books</h2>
          <a href="/qa" className="text-sky-400 hover:text-sky-300">Ask a Question</a>
        </div>
        {loading ? (
          <p className="text-slate-400">Loading books...</p>
        ) : books.length === 0 ? (
          <p className="text-slate-400">No books uploaded yet.</p>
        ) : (
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {books.map((book) => (
              <BookCard key={book.id} book={book} />
            ))}
          </div>
        )}
      </section>
    </main>
  )
}
