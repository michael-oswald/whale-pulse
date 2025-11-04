import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        'whale-blue': '#0066cc',
        'signal-bullish': '#10b981',
        'signal-bearish': '#ef4444',
        'signal-neutral': '#6b7280',
      },
    },
  },
  plugins: [],
}
export default config
