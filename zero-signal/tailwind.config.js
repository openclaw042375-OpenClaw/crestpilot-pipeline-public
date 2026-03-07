/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        zs: {
          bg: '#0a0b0f',
          sidebar: '#0d0f14',
          card: '#111318',
          border: '#1e2130',
          cyan: '#00d4ff',
          green: '#22c55e',
          amber: '#f59e0b',
          red: '#ef4444',
          gray: '#4b5563',
          text: '#e2e8f0',
          textMuted: '#94a3b8',
        }
      },
      fontFamily: {
        'mono': ['JetBrains Mono', 'monospace'],
        'heading': ['Barlow Condensed', 'sans-serif'],
        'body': ['Inter', 'sans-serif'],
      }
    },
  },
  plugins: [],
}