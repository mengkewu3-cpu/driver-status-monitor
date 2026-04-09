/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Apple Design System Colors
        apple: {
          bg: '#F5F5F7',
          bgDark: '#1D1D1F',
          gray: '#86868B',
          grayLight: '#D2D2D7',
          blue: '#007AFF',
          blueDark: '#0056CC',
        }
      },
      boxShadow: {
        'apple': '0 4px 24px rgba(0, 0, 0, 0.06)',
        'apple-lg': '0 8px 32px rgba(0, 0, 0, 0.08)',
      },
      borderRadius: {
        'apple': '12px',
        'apple-lg': '16px',
      }
    },
  },
  plugins: [],
}
