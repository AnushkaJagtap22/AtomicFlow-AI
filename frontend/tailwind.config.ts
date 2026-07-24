import type { Config } from 'tailwindcss';
const config: Config = {
  content: ['./pages/**/*.{js,ts,jsx,tsx,mdx}', './components/**/*.{js,ts,jsx,tsx,mdx}', './app/**/*.{js,ts,jsx,tsx,mdx}'],
  theme: {
    extend: {
      colors: {
        'af-bg': '#080A12', 'af-surface': '#0D1117', 'af-border': '#1E2A3B',
        'af-cyan': '#00D4FF', 'af-purple': '#7C3AED', 'af-emerald': '#10B981',
        'af-orange': '#F59E0B', 'af-red': '#EF4444', 'af-text': '#E2E8F0', 'af-muted': '#64748B',
      },
      fontFamily: { sans: ['Inter', 'system-ui', 'sans-serif'], mono: ['JetBrains Mono', 'monospace'] },
      boxShadow: {
        'glow-cyan': '0 0 20px rgba(0, 212, 255, 0.3)',
        'glow-purple': '0 0 20px rgba(124, 58, 237, 0.3)',
        'glow-emerald': '0 0 20px rgba(16, 185, 129, 0.3)',
      },
      keyframes: {
        float: { '0%, 100%': { transform: 'translateY(0px)' }, '50%': { transform: 'translateY(-10px)' } },
        glow: { from: { boxShadow: '0 0 5px rgba(0, 212, 255, 0.2)' }, to: { boxShadow: '0 0 20px rgba(0, 212, 255, 0.6)' } },
      },
      animation: { 'float': 'float 6s ease-in-out infinite', 'glow': 'glow 2s ease-in-out infinite alternate' },
    },
  },
  plugins: [],
};
export default config;
