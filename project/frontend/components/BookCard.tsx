'use client'

import Link from 'next/link'

type Book = {
  id: number
  title: string
  author: string
  rating: string
  description: string
  url: string
  genre: string
}

export default function BookCard({ book }: { book: Book }) {
  return (
    <Link href={`/book/${book.id}`} className="group block rounded-3xl border border-slate-800 bg-slate-900 p-6 transition hover:border-sky-500">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h3 className="text-xl font-semibold text-white">{book.title}</h3>
          <p className="mt-1 text-sm text-slate-400">{book.author || 'Unknown author'}</p>
        </div>
        <span className="rounded-full bg-slate-800 px-3 py-1 text-sm text-slate-300">{book.genre}</span>
      </div>
      <p className="mt-4 text-slate-300 line-clamp-4">{book.description || 'No description available.'}</p>
      <div className="mt-4 flex items-center justify-between text-sm text-slate-400">
        <span>Rating: {book.rating || 'N/A'}</span>
        <span className="text-sky-400 group-hover:text-sky-300">View details →</span>
      </div>
    </Link>
  )
}
