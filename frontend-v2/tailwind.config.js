/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        lumina: {
          base: "#0f172a",
          glass: "rgba(30, 41, 59, 0.7)",
          border: "rgba(255, 255, 255, 0.1)",
          accent: "#38bdf8",
          highlight: "#818cf8"
        }
      },
      backgroundImage: {
        'lumina-gradient': "radial-gradient(circle at top right, #1e293b, #0f172a)",
      },
      backdropBlur: {
        xs: '2px',
      }
    },
  },
  plugins: [],
}
