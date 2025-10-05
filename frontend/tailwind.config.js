/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './app/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  darkMode: 'class', // Enable class-based dark mode
  theme: {
    extend: {
      colors: {
        // Primary Brand Colors
        'shamrock': '#2BAE66',
        'mint': '#98FF98',
        
        // Background Colors
        'linen': '#FAF0E6',
        'bone': '#E3DAC9',
        
        // Accent Colors
        'tangerine': '#F28500',
        'carrot': '#ED9121',
        
        // Text Colors
        'shadow': '#2F2F2F',
        'graphite': '#383838',
      },
      fontFamily: {
        sans: ['var(--font-inter)', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
