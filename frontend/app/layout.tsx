import type { Metadata, Viewport } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'ReasonAI - Simplify Complex Text Instantly',
  description: 'Transform complex documents into clear, easy-to-understand language with AI-powered text simplification.',
}

export const viewport: Viewport = {
  themeColor: '#2BAE66',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body suppressHydrationWarning={true}>{children}</body>
    </html>
  )
}