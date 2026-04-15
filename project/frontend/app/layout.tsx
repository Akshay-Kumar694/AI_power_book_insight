import './globals.css'
import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Book AI Dashboard',
  description: 'Book collection, insights, and RAG-based Q&A',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-950 text-slate-100">
        <div className="mx-auto max-w-7xl px-4 py-6">{children}</div>
      </body>
    </html>
  )
}
