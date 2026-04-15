// frontend/tailwind.config.ts
import type { Config } from 'tailwindcss'

const config: Config = {
    content: [
        './pages/**/*.{js,ts,jsx,tsx,mdx}',
        './components/**/*.{js,ts,jsx,tsx,mdx}',
        './app/**/*.{js,ts,jsx,tsx,mdx}',
    ],
    darkMode: 'class',
    theme: {
        extend: {
            colors: {
                'primary': '#01696f',
                'primary-hover': '#0c4e54',
                'primary-active': '#0f3638',
                'surface': '#f9f8f5',
                'surface-2': '#fbfbf9',
                'border-subtle': 'rgba(40,37,29,0.12)',
                'text-muted': '#7a7974',
                'text-faint': '#bab9b4',
            },
            fontFamily: {
                sans: ['var(--font-body)', 'system-ui', 'sans-serif'],
                display: ['var(--font-display)', 'Georgia', 'serif'],
            },
        },
    },
    plugins: [],
}

export default config