/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        forensic: {
          bg: "#070B14",
          surface: "#0D1322",
          card: "#111A2E",
          border: "#1E293B",
          accent: "#3B82F6",
          cyan: "#06B6D4",
        },
      },
    },
  },
  plugins: [],
};
